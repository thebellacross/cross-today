"""Seeded source-word combinations and composition methods, as in the early editions."""
from collections import Counter
from copy import deepcopy
from itertools import permutations
from pathlib import Path
import re

VERSION = 'source-word-chance-titles-6'
IGNORED = {'audio', 'freeze', 'wav', 'aif', 'the'}


def source_words(reports):
    names = dict.fromkeys(e.get('name', '') for report in reports for e in report.get('events', []))
    words = []
    for name in names:
        stem = Path(str(name).replace('\\', '/')).stem
        stem = re.sub(r'\[[^\]]*\]|\([^)]*\)', ' ', stem)
        words.extend(w for w in re.findall(r'[^\W\d_]+', stem, flags=re.UNICODE)
                     if len(w) > 1 and w.lower() not in IGNORED)
    return list(dict.fromkeys(words))


def method_for(report):
    # The engine's selected method/form is the naming authority. In particular,
    # baseline and loops do not become Tape because most events read tape.
    return str(report.get('main_technique') or report.get('form')
               or report.get('plan', {}).get('form') or 'composition').title()


def draw_words(words, rng):
    return [str(w) for w in rng.choice(words, size=min(2, len(words)), replace=False)] if words else ['Fragment']


def title_for(report, rng, used=(), index=None, history=None):
    words = source_words([report])
    selected = draw_words(words, rng)
    method = method_for(report)
    title = ' '.join(selected + [method])
    # Prefer an unused combination of this track's own source words when one
    # exists. Use a copied RNG so naming retries cannot change later music seeds.
    unavailable = set(history or {}) | set(used)
    if title in unavailable and words:
        candidates = [list(pair) for pair in permutations(words, min(2, len(words)))
                      if ' '.join(list(pair) + [method]) not in unavailable]
        if candidates:
            selected = candidates[int(deepcopy(rng).integers(len(candidates)))]
            title = ' '.join(selected + [method])
    report['title_basis'] = {'version': VERSION, 'scope': 'track', 'source_words': words,
        'selected_words': selected, 'method': method, 'base_title': title,
        'meaning': 'Seeded draw of up to two words from all used source names, then the engine-selected main technique or composition form. A suffix is added only to distinguish identical names across the edition history.'}
    return title


def finalize_titles(reports, history=None):
    """Number only same-name groups, independently of playlist position."""
    bases = [r.get('title_basis', {}).get('base_title', r['title']) for r in reports]
    counts = Counter(history or {}) + Counter(bases)
    seen = Counter(history or {})
    for report, base in zip(reports, bases):
        seen[base] += 1
        report['title'] = f'{base} {seen[base]:02d}' if counts[base] > 1 else base
        basis = report.setdefault('title_basis', {})
        report['naming'] = {'version': 'purposeful-numbers-1', 'base': base, 'number': seen[base]}
        basis['base_title'] = base
        basis['disambiguation'] = ({'kind': 'same-title', 'number': seen[base], 'count': counts[base]}
                                   if counts[base] > 1 else None)
    return reports


def album_title(reports, rng):
    words = source_words(reports)
    methods = list(dict.fromkeys(method_for(r) for r in reports))
    forms = list(dict.fromkeys(str(r.get('form') or r.get('plan', {}).get('form') or 'composition').title() for r in reports))
    method = methods[0] if len(methods) == 1 else forms[0] if len(forms) == 1 else 'Mixed Forms'
    used = {r.get('title_basis', {}).get('base_title', r.get('title', '')) for r in reports}
    selected = []
    for _ in range(20):
        selected = draw_words(words, rng)
        title = ' '.join(selected + [method])
        if title not in used:
            break
    else:
        selected = []
        title = method + ' Edition'
    basis = {'version': VERSION, 'scope': 'whole-album', 'tracks_considered': len(reports),
        'source_words': words, 'selected_words': selected, 'methods': methods, 'forms': forms,
        'meaning': 'A separate seeded draw from the whole edition’s materials and methods; never the first track’s name.'}
    return title, basis
