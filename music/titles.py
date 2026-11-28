"""Short noun-led names; these are editorial choices, not a learned voice."""
VERSION = 'noun-led-titles-3'

TRACKS = {
    'weave-and-reprise': ['Common Ground', 'Familiar Strangers', 'The Same Room', 'Loose Ends', 'Afterimage', 'A Second Skin'],
    'depart-and-return': ['Elsewhere', 'The Other Side', 'A Little Distance', 'Empty Room', 'Way Home', 'Something Familiar'],
    'circulate-and-transform': ['Double Exposure', 'Parallax', 'Other Selves', 'Inside Out', 'Orbit', 'Another Body'],
    'conversation-and-return': ['Between Us', 'Two Voices', 'Side by Side', 'Strange Company', 'Undertone', 'Shared Air'],
    'gathering-and-release': ['Open Water', 'Under the Surface', 'Loose Dust', 'The Clearing', 'Thin Air', 'Afterglow'],
    'crossing-perspectives': ['Passing Light', 'Blind Spot', 'Two Windows', 'In Between', 'Shadows', 'Side Streets'],
}
FALLBACK = ['Night Glass', 'Low Tide', 'Still Life', 'Edge of Sleep', 'Warm Static', 'A Place Nearby', 'Faint Lines', 'Soft Focus', 'Daydream', 'Half Light', 'Another Room', 'Overtones', 'The Space Between', 'Almost Home', 'A Quiet Corner', 'Open Sky']


def title_for(report, rng, used=()):
    arc=report.get('process');candidates=TRACKS.get(arc, FALLBACK)
    available=[t for t in candidates if t not in used]
    if not available:available=[t for t in dict.fromkeys([t for rows in TRACKS.values() for t in rows]+FALLBACK) if t not in used]
    if not available:raise ValueError('No distinct concise title remains.')
    title=str(rng.choice(available))
    report['title_basis']={'version':VERSION,'arc':arc,'scope':'track','style':'Mix images, feelings and short concepts according to the track; mainly nouns and short phrases.',
        'meaning':'Editorial association with the saved form; not a learned artist voice or a claim about the recording location.'}
    return title


def album_title(reports, rng):
    arcs=[r.get('process') for r in reports]
    recurring=sum(r.get('plan',{}).get('development',{}).get('mode')=='motivic' for r in reports)
    candidates=['Between Days','Passing Hours','No Fixed Place','Two Sides','Open Space']
    if recurring>len(reports)/2:candidates=['Other Rooms','A Familiar Place','Near and Far','Inner Weather','The Returning Tide']
    used={r.get('title') for r in reports}
    title=str(rng.choice([t for t in candidates if t not in used]))
    basis={'version':VERSION,'scope':'whole-album','tracks_considered':len(reports),'forms':arcs,'recurring_theme_tracks':recurring,'style':'noun-led phrases'}
    return title,basis
