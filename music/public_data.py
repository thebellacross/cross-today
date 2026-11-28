"""Public listening scores contain musical facts, never private replay state."""
EVENT_KEYS = ('event_id','section_id','start','duration','tail_seconds','active_until','lane','role','action','relation_to','name','segment_start','segment_end','technique','gain','motif_id','operations')


def pick(value, keys):
    return {k:value[k] for k in keys if k in value}


def score(data):
    tracks=[]
    for t in data['tracks']:
        development=t.get('arrangement',t.get('plan',{}).get('development',{}))
        sections=t.get('arrangement',{}).get('sections',t.get('plan',{}).get('sections',t.get('sections',[])))
        tracks.append({**pick(t,('n','title','duration','form','process','lanes')),
            'events':[pick(e,EVENT_KEYS) for e in t['events']],
            'arrangement':{**pick(development,('mode','arc')),
                'sections':[pick(s,('section_id','start','end','purpose','foreground')) for s in sections]}})
    return {'schema':2,'album':data['album'],'tracks':tracks}


def provenance(data, album):
    return {'schema':2,'album':album['id'],'artist':album['artist'],'day':album['day'],'seed':album['seed'],
        'sources':[pick(c,('name','seconds','channels','sample_rate')) for c in data['sources']],
        'description':'CROSS composes with recordings selected from the artist’s own sound collection. Chance helps shape their timing, layers and transformations.'}
