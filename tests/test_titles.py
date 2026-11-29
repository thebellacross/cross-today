import numpy as np
from music.titles import title_for, album_title, material_name


def test_title_uses_actual_material_and_processing_instead_of_story_labels():
    r={'process':'weave-and-reprise','events':[
        {'name':'5-Grand Piano 7 (Freeze) [2021-01-21 123257].wav','technique':'tape','duration':20},
        {'name':'Audio.wav','technique':'reverse','duration':2}]}
    assert title_for(r,np.random.default_rng(1))=='Grand Piano Tape 01'
    r['process']='fictional-mood'
    assert title_for(r,np.random.default_rng(99))=='Grand Piano Tape 01'
    r['events'][0]['technique']='loop'
    assert title_for(r,np.random.default_rng(1))=='Grand Piano Loop 01'
    assert material_name('1A - G# Minor (Freeze) [2019-12-24 134541]-2.aif')=='G# Minor'


def test_generic_source_names_use_only_present_processes():
    r={'events':[{'name':'0001 10-Audio R.wav','technique':'tape','duration':8},
                 {'name':'Audio.wav','technique':'reverse','duration':2}]}
    assert title_for(r,None)=='Tape / Reverse 01'
    r['events'][1]['gain']=0
    assert title_for(r,None)=='Tape 01'
    assert title_for({'process':'conversation-and-return'},None)=='Recorded Sound 01'


def test_album_name_considers_all_tracks_not_first_or_narrative():
    tracks=[{'events':[{'technique':'reverse','duration':2}]},
            {'events':[{'technique':'loop','duration':20}]}]
    name,basis=album_title(tracks,None)
    assert name=='Loop Studies'
    assert album_title(list(reversed(tracks)),None)[0]==name
    assert basis['tracks_considered']==2
    assert basis['process_weights']=={'reverse':2,'loop':20}
