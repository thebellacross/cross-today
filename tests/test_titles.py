import copy
import numpy as np
from music.titles import title_for, album_title, source_words, finalize_titles


def test_early_rule_draws_from_all_materials_and_keeps_composition_form():
    report={'form':'baseline','events':[
        {'name':'Grand Piano [2021-01-21 123257].wav','technique':'tape','duration':100},
        {'name':'G# Minor (Freeze).aif','technique':'tape','duration':1}]}
    title=title_for(report,np.random.default_rng(7),index=2)
    assert title.endswith(' Baseline')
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
    assert title_for(r,np.random.default_rng(1),index=3)=='Minor Cross'
    r={'form':'loops','events':[{'name':'001 Audio 7.wav','technique':'tape','duration':3}]}
    assert title_for(r,np.random.default_rng(1))=='Fragment Loops'
    assert source_words([{'events':[{'name':'/private/folder/Grand Piano (Freeze) [2026-11-29].wav'}]}])==['Grand','Piano']


def test_album_draw_uses_all_tracks_and_never_copies_a_track_name():
    tracks=[{'form':'fontana','title':'Grand Fontana','events':[{'name':'Grand.wav'}]},
            {'form':'fontana','title':'Minor Fontana','events':[{'name':'Minor.wav'}]}]
    name,basis=album_title(tracks,np.random.default_rng(4))
    assert name.endswith(' Fontana')
    assert basis['source_words']==['Grand','Minor'] and basis['tracks_considered']==2
    assert set(basis['selected_words'])=={'Grand','Minor'}
    single=[{'form':'loops','title':'Minor Loops','events':[{'name':'Minor.wav'}]}]
    assert album_title(single,np.random.default_rng(4))[0]=='Loops Edition'


def test_suffixes_only_disambiguate_same_names_not_track_positions():
    names=['AirUpThere Juno Loops','Minor Fusion','Fragment Fusion','Fragment Fusion','back Fsharp Automaton','rim Fusion']
    reports=[{'n':i+1,'title':name,'title_basis':{'base_title':name}} for i,name in enumerate(names)]
    finalize_titles(reports)
    assert [r['title'] for r in reports]==['AirUpThere Juno Loops','Minor Fusion','Fragment Fusion 01','Fragment Fusion 02','back Fsharp Automaton','rim Fusion']
    assert reports[2]['title_basis']['disambiguation']=={'kind':'same-title','number':1,'count':2}
    assert reports[0]['title_basis']['disambiguation'] is None
    before=copy.deepcopy(reports);finalize_titles(reports);assert reports==before
    # Numbers that belong to an existing name are not removed by formatting.
    genuine=[{'title':'5 AM'},{'title':'Study 02'}];finalize_titles(genuine)
    assert [r['title'] for r in genuine]==['5 AM','Study 02']


def test_history_prefers_unused_real_source_combinations_without_changing_audio_rng():
    report={'form':'loops','events':[{'name':'Grand Piano Minor.wav'}]}
    old_rng=np.random.default_rng(7);base=title_for(copy.deepcopy(report),old_rng)
    new_rng=np.random.default_rng(7);r=copy.deepcopy(report);new=title_for(r,new_rng,history={base:1})
    assert new!=base and set(r['title_basis']['selected_words']) <= {'Grand','Piano','Minor'}
    assert old_rng.bit_generator.state==new_rng.bit_generator.state
    fallback={'form':'fusion','events':[{'name':'001 Audio.wav'}]}
    fallback['title']=title_for(fallback,np.random.default_rng(2),history={'Fragment Fusion':7})
    finalize_titles([fallback],{'Fragment Fusion':7})
    assert fallback['title']=='Fragment Fusion 08'
    assert fallback['naming']['number']==8
