"""Names from recorded materials and rendered processes, following the first edition."""
from collections import Counter
from pathlib import Path
import re

VERSION = 'material-process-titles-4'
TECHNIQUES = {
    'tape': 'Tape', 'reverse': 'Reverse', 'loop': 'Loop', 'hits': 'Pulse',
    'varispeed': 'Varispeed', 'playhead': 'Playhead', 'mosaic': 'Mosaic',
    'spectral': 'Spectral', 'cross': 'Cross Synthesis', 'room': 'Room',
    'freeze': 'Freeze', 'weather': 'Weather', 'data': 'Data',
}
GENERIC = {'audio', 'freeze', 'wav', 'aif', 'aiff', 'mp3', 'flac', 'prepared', 'r', 'l', 'the'}


def process_weights(report):
    weights = Counter()
    for event in report.get('events', []):
        technique = event.get('technique')
        if technique in TECHNIQUES:
            weights[technique] += max(0., float(event.get('duration', 0))) * max(0., float(event.get('gain', 1)))
    return Counter({k: v for k, v in weights.items() if v > 0})


def material_name(name):
    # Keep a short phrase from the actual source name, including named keys;
    # never infer an instrument, mood, recording location or track tonality.
    stem = Path(str(name).replace('\\', '/')).stem
    stem = re.sub(r'\[[^\]]*\]|\([^)]*\)', ' ', stem)
    stem = re.sub(r'^(?:\d+[A-Za-z]?\s*[- ]*)+', '', stem)
    words = re.findall(r'[^\W\d_]+[#♯♭]?', stem, flags=re.UNICODE)
    return ' '.join([w for w in words if w.lower() not in GENERIC][:2])


def title_for(report, rng, used=()):
    weights = process_weights(report)
    ranked = weights.most_common()
    main = ranked[0][0] if ranked else report.get('main_technique')
    process = TECHNIQUES.get(main, 'Recorded Sound')
    sources = Counter()
    for event in report.get('events', []):
        sources[event.get('name', '')] += max(0., float(event.get('duration', 0))) * max(0., float(event.get('gain', 1)))
    source = sources.most_common(1)[0][0] if sources else ''
    material = material_name(source)
    if material:
        base = f'{material} {process}'
    elif len(ranked) > 1 and ranked[1][1] / sum(weights.values()) >= .15:
        base = f'{process} / {TECHNIQUES[ranked[1][0]]}'
    else:
        base = process
    index = int(report.get('n') or len(used) + 1)
    title = f'{base} {index:02d}'
    while title in used:
        index += 1
        title = f'{base} {index:02d}'
    report['title_basis'] = {'version': VERSION, 'scope': 'track', 'source_name': source,
        'material_label': material, 'process_weights': dict(weights), 'ordinal': index,
        'meaning': 'Source name plus actual processing, with an edition sequence number. Weights are event duration times gain, not a perceptual listening judgment.'}
    return title


def album_title(reports, rng):
    weights = Counter()
    for report in reports:
        weights.update(process_weights(report))
    ranked = weights.most_common()
    title = 'Recorded Sound Studies'
    if ranked:
        if ranked[0][1] / sum(weights.values()) >= .55:
            title = TECHNIQUES[ranked[0][0]] + ' Studies'
        else:
            title = 'Mixed Processes'
    basis = {'version': VERSION, 'scope': 'whole-album', 'tracks_considered': len(reports),
        'process_weights': dict(weights), 'meaning': 'The processing used across the whole edition, independent of its first track.'}
    return title, basis
