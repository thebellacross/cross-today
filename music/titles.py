"""Seeded source-word combinations and composition methods, as in the early editions."""
from pathlib import Path
import re

VERSION = 'source-word-chance-titles-5'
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


def title_for(report, rng, used=(), index=None):
    words = source_words([report])
    selected = draw_words(words, rng)
    method = method_for(report)
    index = int(index or report.get('n') or len(used) + 1)
    base = ' '.join(selected + [method])
    title = f'{base} {index:02d}'
    while title in used:
        index += 1
        title = f'{base} {index:02d}'
    report['title_basis'] = {'version': VERSION, 'scope': 'track', 'source_words': words,
        'selected_words': selected, 'method': method, 'ordinal': index,
        'meaning': 'Seeded draw of up to two words from all used source names, then the engine-selected main technique or composition form and track number. Source words do not assert the whole track’s key, mood or location.'}
    return title


def album_title(reports, rng):
    words = source_words(reports)
    methods = list(dict.fromkeys(method_for(r) for r in reports))
    forms = list(dict.fromkeys(str(r.get('form') or r.get('plan', {}).get('form') or 'composition').title() for r in reports))
    method = methods[0] if len(methods) == 1 else forms[0] if len(forms) == 1 else 'Mixed Forms'
    used = {r.get('title', '').rsplit(' ', 1)[0] for r in reports}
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
