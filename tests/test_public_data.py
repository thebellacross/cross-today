import json
import zipfile
from pathlib import Path
from test_story import recordings
from music.common import config,file_hash
from music.album import create_album
from music.public_data import score,album as public_album
from music.titles import title_for,album_title,finalize_titles
import numpy as np


def test_album_exports_keep_full_replay_private_and_names_independent(recordings,tmp_path):
    snapshot,cache,g,analysis=recordings
    settings={**config(),'generation':{**g,'tracks':[3,3],'track_count_weights':[1],'candidate_count':1,'pure_day_probability':0,'renderer':'composition'},'engine_ref':'engine-v20'}
    folder=tmp_path/'release'
    folder.mkdir();(folder/'private-notes.json').write_text('UNRELATED_PRIVATE_SENTINEL')
    result=create_album(snapshot,cache,folder,120,'2026-11-29',13,settings=settings,short=8,
        preference={'profile':{'id':'SECRET_PROFILE_SENTINEL','revision':7,'rules':{'development':{'mode':'motivic'}}}})
    assert result['title'] not in [t['title'] for t in result['tracks']]
    assert len({t['title'] for t in result['tracks']})==3
    assert result['private_replay']['sha256']==file_hash(folder/'.replay.json')
    assert 'SECRET_PROFILE_SENTINEL' in (folder/'.replay.json').read_text()
    assert '.replay.json' not in result['assets']
    assert 'private-notes.json' not in result['assets']
    for name in ('album.json','score.json','provenance.json'):
        text=(folder/name).read_text()
        assert not any(word in text for word in ('SECRET_PROFILE_SENTINEL','private_replay','model_version','selection','configuration','feedback'))
    public=json.loads((folder/'score.json').read_text())
    assert all(t['events'] and set(t)=={'n','title','duration','events'} for t in public['tracks'])
    assert all(set(e) <= {'start','duration','tail_seconds','active_until','name','segment_start','segment_end','technique'} for t in public['tracks'] for e in t['events'])
    assert all(t['plan']['development']['mode']=='motivic' for t in json.loads((folder/'.replay.json').read_text())['tracks'])
    assert not {'engine','engine_ref','title_basis','snapshot','private_replay','rules'} & public_album(result).keys()
    assert score(public)==public
    for name in result['downloads'].values():
        with zipfile.ZipFile(folder/name) as z:
            assert '.replay.json' not in z.namelist()
            for n in ('score.json','provenance.json'):
                assert 'SECRET_PROFILE_SENTINEL' not in z.read(n).decode()
            assert json.loads(z.read('score.json'))==public
            assert 'hash=' not in (folder/'score.txt').read_text()
            assert 'Engine' not in z.read('credits.txt').decode()


def test_identical_generated_names_get_group_numbers_and_album_stays_independent():
    rng=np.random.default_rng(4);reports=[]
    for i in range(30):
        r={'process':'weave-and-reprise','plan':{'development':{'mode':'motivic'}}}
        r['title']=title_for(r,rng,[x['title'] for x in reports]);reports.append(r)
    assert len({r['title'] for r in reports})==1
    finalize_titles(reports)
    assert len({r['title'] for r in reports})==30
    assert all(len(r['title'].split())<=5 for r in reports)
    title,basis=album_title(reports,rng)
    assert title not in [r['title'] for r in reports] and basis['tracks_considered']==30
