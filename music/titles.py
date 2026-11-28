"""Short active titles grounded in form; album names consider every track."""
VERSION = 'concise-titles-2'

TRACKS = {
    'weave-and-reprise': ['Hold the Thread', 'Weave Through', 'Come Around', 'Join Again', 'Draw Together', 'Carry On'],
    'depart-and-return': ['Step Away', 'Find the Way Back', 'Return Changed', 'Let Go', 'Reach Across', 'Come Back'],
    'circulate-and-transform': ['Trade Places', 'Turn Again', 'Change Shape', 'Shift the Ground', 'Move Through', 'Circle Back'],
    'conversation-and-return': ['Answer Back', 'Meet Again', 'Trade Places', 'Reach Across', 'Pass It On', 'Follow Through'],
    'gathering-and-release': ['Gather', 'Open Out', 'Let Go', 'Draw Together', 'Fall Away', 'Make Room'],
    'crossing-perspectives': ['Cross Paths', 'Shift Focus', 'Move Closer', 'Step Aside', 'Turn Toward', 'Look Back'],
}
FALLBACK = ['Follow the Sound', 'Move On', 'Draw Near', 'Break Away', 'Hold On', 'Branch Out', 'Pull Apart', 'Stretch Out', 'Pass Through', 'Turn In', 'Lead On', 'Keep Moving', 'Rise Together', 'Drift Apart', 'Wait Here', 'Flow Back']


def title_for(report, rng, used=()):
    arc=report.get('process');candidates=TRACKS.get(arc, FALLBACK)
    available=[t for t in candidates if t not in used]
    if not available:available=[t for t in dict.fromkeys([t for rows in TRACKS.values() for t in rows]+FALLBACK) if t not in used]
    if not available:raise ValueError('No distinct concise title remains.')
    title=str(rng.choice(available))
    report['title_basis']={'version':VERSION,'arc':arc,'scope':'track','meaning':'Editorial title of the saved form; not a learned interpretation or a claim about recording location.'}
    return title


def album_title(reports, rng):
    arcs=[r.get('process') for r in reports]
    recurring=sum(r.get('plan',{}).get('development',{}).get('mode')=='motivic' for r in reports)
    candidates=['Trace the Flow','Follow the Sound','Cross Currents','Move Together','Change Shape']
    if recurring>len(reports)/2:candidates=['Carry the Thread','Keep Returning','Weave Together','Find the Way','Keep Circling']
    used={r.get('title') for r in reports}
    title=str(rng.choice([t for t in candidates if t not in used]))
    basis={'version':VERSION,'scope':'whole-album','tracks_considered':len(reports),'forms':arcs,'recurring_theme_tracks':recurring}
    return title,basis
