import copy
import numpy as np
from music.titles import title_for, album_title, source_words


def test_early_rule_draws_from_all_materials_and_keeps_composition_form():
    report={'form':'baseline','events':[
        {'name':'Grand Piano [2021-01-21 123257].wav','technique':'tape','duration':100},
        {'name':'G# Minor (Freeze).aif','technique':'tape','duration':1}]}
    title=title_for(report,np.random.default_rng(7),index=2)
    assert title.endswith(' Baseline 02')
    assert set(report['title_basis']['selected_words']) <= {'Grand','Piano','Minor'}
    assert len(report['title_basis']['selected_words'])==2
    assert report['title_basis']['source_words']==['Grand','Piano','Minor']
    changed=copy.deepcopy(report);changed['events'][1]['duration']=1000
    assert title_for(changed,np.random.default_rng(7),index=2)==title
    variants={title_for(copy.deepcopy(report),np.random.default_rng(seed),index=2) for seed in range(10)}
    assert len(variants)>1


def test_main_method_and_fallback_follow_the_engine_not_event_majority():
    r={'form':'fusion','main_technique':'cross','events':[
        {'name':'Minor.wav','technique':'tape','duration':100},
        {'name':'Audio.wav','technique':'cross','duration':1}]}
    assert title_for(r,np.random.default_rng(1),index=3)=='Minor Cross 03'
    r={'form':'loops','events':[{'name':'001 Audio 7.wav','technique':'tape','duration':3}]}
    assert title_for(r,np.random.default_rng(1))=='Fragment Loops 01'
    assert source_words([{'events':[{'name':'/private/folder/Grand Piano (Freeze) [2026-11-29].wav'}]}])==['Grand','Piano']


def test_album_draw_uses_all_tracks_and_never_copies_a_track_name():
    tracks=[{'form':'fontana','title':'Grand Fontana 01','events':[{'name':'Grand.wav'}]},
            {'form':'fontana','title':'Minor Fontana 02','events':[{'name':'Minor.wav'}]}]
    name,basis=album_title(tracks,np.random.default_rng(4))
    assert name.endswith(' Fontana')
    assert basis['source_words']==['Grand','Minor'] and basis['tracks_considered']==2
    assert set(basis['selected_words'])=={'Grand','Minor'}
    single=[{'form':'loops','title':'Minor Loops 01','events':[{'name':'Minor.wav'}]}]
    assert album_title(single,np.random.default_rng(4))[0]=='Loops Edition'
