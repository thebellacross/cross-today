"""Listener exports: source names, audible timing and basic processing only."""
EVENT_KEYS = ('start','duration','tail_seconds','active_until','name','segment_start','segment_end','technique')


def pick(value, keys):
    return {k:value[k] for k in keys if k in value}


def score(data):
    return {'schema':3,'album':data['album'],'tracks':[
        {**pick(t,('n','title','duration')),'events':[pick(e,EVENT_KEYS) for e in t['events']]}
        for t in data['tracks']]}


def score_text(data):
    lines=[]
    for t in score(data)['tracks']:
        lines.append(f"{t['n']:02d}. {t['title']}")
        for e in t['events']:
            lines.append(f"{e['start']:.3f}s +{e['duration']:.3f}s · {e['name']} · {e['technique']} · source {e['segment_start']:.3f}–{e['segment_end']:.3f}s")
    return '\n'.join(lines)+'\n'


def album(data):
    return {**pick(data,('schema','id','day','catalog','number','title','title_revision','artist','seed','duration','palette','turns','cover','cover_small','banner','score','downloads','assets','final')),
        'tracks':[pick(t,('n','title','duration','src','wav')) for t in data['tracks']],
        'credits':'Recordings and artistic direction by CROSS. Composed from the artist’s own sound collection.'}


def provenance(data, album):
    return {'schema':3,'album':album['id'],'artist':album['artist'],'day':album['day'],
        'sources':[pick(c,('name',)) for c in data['sources']]}
