"""Audible recurrence and identity, not just a story label or source filename."""
import copy
import json
import numpy as np
import pytest
from test_story import recordings
from music.plan import plan_composition
from music.renderer import render_plan, render_event, read_cycle
from music.preference import proposals


def plan(recordings, seed=7, seconds=180, **controls):
    s,cache,g,analysis=recordings
    g=copy.deepcopy(g);g['development']['mode']='motivic';g.setdefault('controls',{}).update(controls)
    return plan_composition(s,seed,seconds,g,analysis=analysis)


def test_the_same_phrase_leaves_and_returns_while_voices_develop(recordings):
    forms=set();techniques=set()
    for seed in range(12):
        p=plan(recordings,seed);forms.add(p['process'])
        primary=p['events'][0]['motif_id'];entries=[e for e in p['events'] if e['motif_id']==primary]
        assert len(entries)>=2
        assert entries[1]['start']>entries[0]['start']+entries[0]['duration']+p['development']['unit_seconds']
        assert len({json.dumps(e['transform'],sort_keys=True) for e in entries})==1
        assert entries[1]['action']=='return' and entries[1]['relation_to']==entries[0]['event_id']
        assert any(e['start']<s['start']<e['start']+e['duration'] for e in p['events'] for s in p['sections'])
        layers=[sum(e['start']<=t<e['start']+e['duration'] for e in p['events']) for t in range(180)]
        assert max(layers)>=3 and np.mean(np.array(layers)>=2)>.6
        assert max(e['duration'] for e in p['events'])<p['duration']
        assert all(len({v for _,v in e['automation']['level']})>1 for e in p['events'])
        techniques.update(e['transform']['technique'] for e in p['events'])
        # There are more occurrences than motifs, with one exact window per motif.
        assert len({e['motif_id'] for e in p['events']})<len(p['events'])
    assert len(forms)==3 and len(techniques)>=4 and 'loop' in techniques


def test_return_replays_identical_input_and_saved_plan_replays_audio(recordings):
    s,cache,g,analysis=recordings;p=plan(recordings,7,24)
    by={c['id']:c for c in s['clips']};primary=p['events'][0]['motif_id']
    e=[e for e in p['events'] if e['motif_id']==primary]
    a=render_event(e[0],by,cache,p['sample_rate'],'input');b=render_event(e[1],by,cache,p['sample_rate'],'input')
    assert np.array_equal(a[:min(len(a),len(b))],b[:min(len(a),len(b))])
    sound,report,stems=render_plan(p,s,cache,True)
    replay,_,_=render_plan(json.loads(json.dumps(p)),s,cache)
    assert np.array_equal(sound,replay) and report['clipped_samples']==0
    assert report['musical_analysis']['audible_three_voice_fraction']>.1
    candidates=proposals(p,s,7,limit=3,evidence=report)
    assert len(candidates)==3
    for v in candidates:
        assert [(e['start'],e['motif_id'],e['transform']) for e in v['events']]==[(e['start'],e['motif_id'],e['transform']) for e in p['events']]


def test_short_samples_keep_written_rest_and_loop_off_is_respected(recordings):
    x=np.ones((200,2));w={'start_frame':0,'end_frame':100,'crossfade_frames':0,'repeat':True}
    y=read_cycle(x,np.arange(600),w,200)
    assert np.any(y[:100]) and not np.any(y[100:200])
    assert np.array_equal(y[:200],y[200:400])
    p=plan(recordings,loop_activity=0,processing_intensity=0,space_motion=0,bit_damage=0)
    for e in p['events']:
        w=e['transform']['read_window']
        assert not w['repeat'] and e['duration']<=(w['end_frame']-w['start_frame'])/p['sample_rate']+1e-6
        assert e['transform']['technique']=='tape' and not e['effects']


def test_tiny_and_long_plans_have_valid_bounds_and_budgets(recordings):
    s,cache,g,analysis=recordings
    for seconds in (8,68,617,780):
        p=plan(recordings,11,seconds)
        assert len(p['events'])<=100
        assert all(0<=e['start']<e['start']+e['duration']<=seconds+1e-6 for e in p['events'])
        assert all(np.all(np.diff(np.array(e['automation']['level'])[:,0])>0) for e in p['events'])
    g=copy.deepcopy(g);g.update(development={'mode':'motivic'},max_events=2)
    p=plan_composition(s,4,80,g,analysis=analysis)
    assert len(p['events'])<=2
