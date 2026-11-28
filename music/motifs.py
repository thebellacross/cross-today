"""Develop a small cast of exact phrases, including silence and ensemble returns.

Identity is a frozen source interval and cycle, never just a recording filename.
Section boundaries automate continuing voices; only an actual withdrawal ends
an occurrence. Re-entry uses the same phrase, transform seed and relative phase.
"""
import copy
import numpy as np
from .common import digest
from .development import points, refresh_focus
from .musical import affinity
from .mixing import master_settings
from .story import source_window

VERSION = 'motivic-1'
ACTIONS = ['level-balance', 'echo-space', 'room-space', 'gentler-glue']

# Columns are identities, not new samples. Zero means a real absence.
FORMS = {
    'weave-and-reprise': [
        ('introduce', [.95, 0, 0, 0]), ('interweave', [.8, .65, 0, 0]),
        ('gather', [.65, 1, .55, .3]), ('depart', [0, .8, 1, .4]),
        ('transform', [0, .3, .75, 1]), ('recall', [.7, 0, .6, .5]),
        ('rejoin', [1, .75, .4, .35]), ('release', [.7, .3, 0, 0])],
    'depart-and-return': [
        ('introduce', [1, .35, 0, 0]), ('answer', [.55, 1, .4, 0]),
        ('overlap', [.8, .65, .85, .35]), ('depart', [0, .45, 1, .55]),
        ('open', [0, 0, .55, 1]), ('recall', [.85, .5, .65, 0]),
        ('rejoin', [.65, 1, .4, .4]), ('release', [.8, .35, 0, 0])],
    'circulate-and-transform': [
        ('introduce', [.9, 0, .3, 0]), ('interweave', [.65, 1, .45, 0]),
        ('overlap', [1, .65, .35, .6]), ('depart', [0, 1, .8, .35]),
        ('exchange', [0, .4, 1, .75]), ('recall', [.9, 0, .55, .65]),
        ('rejoin', [.65, 1, .7, .3]), ('release', [.8, .3, 0, 0])],
}


def cast(clips, analysis, rng, random):
    by_source = {}
    for c in sorted(clips, key=lambda c: c['id']):
        by_source.setdefault(c['source_hash'], []).append(c)
    pool = [max(rows, key=lambda c: c['seconds']) for rows in by_source.values()]
    # Prefer a phrase long enough to recognise, without favoring louder files.
    anchors = [c for c in pool if c['seconds'] >= 2] or pool
    anchor = anchors[int(rng.integers(len(anchors))) if random else 0]
    chosen = [anchor]
    while len(chosen) < min(4, len(pool)):
        available = [c for c in pool if c not in chosen]
        if random: available = [available[i] for i in rng.permutation(len(available))]
        reference = analysis.get(anchor['id'], {})
        # Unknown pitch stays eligible. Compatibility is a soft choice, not a
        # forced key or permission to retune an environmental recording.
        available.sort(key=lambda c: affinity(reference, analysis.get(c['id'], {})) or 0., reverse=True)
        choice = int(rng.integers(min(3, len(available)))) if random else 0
        chosen.append(available[choice])
    return chosen


def arrange(plan, snapshot, settings, analysis=None):
    from .plan import event, rng_for, source_span
    analysis = analysis or {}
    seed, sr, duration, c = plan['seed'], plan['sample_rate'], plan['duration'], plan['controls']
    r = rng_for(seed, VERSION); random = c['structure_randomness']
    chosen = cast(snapshot['clips'], analysis, r, random)
    budget = int(settings.get('max_events', 100))
    if budget < 8: chosen = chosen[:max(1, budget//2)]
    arc = str(r.choice(list(FORMS))) if random else 'weave-and-reprise'
    stages = copy.deepcopy(FORMS[arc])
    # Longer works revisit and develop this cast, rather than add new identities
    # every few seconds. The primary theme still has a clear central absence.
    extras = min(8, max(0, int(duration/55)-4))
    for i in range(extras):
        row = ([0, .85, .55, .35] if i%2 == 0 else [.65, .3, 1, .5])
        stages.insert(3+i, ('develop' if i%2 == 0 else 'revisit', row))
    unit = min(float(r.uniform(4, 8)) if random else 6., max(.25, duration/(len(stages)*2)))
    unit = round(unit*sr)/sr
    cycles = max(len(stages), int(duration/unit))
    weights = r.uniform(.8, 1.3, len(stages)) if random else np.ones(len(stages))
    counts = np.ones(len(stages), int)
    for i in range(cycles-len(stages)):
        counts[int(np.argmax(weights/(counts+.5)))] += 1
    boundaries = np.r_[0, np.cumsum(counts)*unit]; boundaries[-1] = duration
    sections = [{'section_id':f'm{i:02d}', 'start':float(a), 'end':float(b),
        'purpose':purpose, 'process':arc, 'transition':{'kind':'continuous', 'seconds':0},
        'foreground':None, 'density':sum(v>0 for v in row[:len(chosen)])/len(chosen),
        'variation_rate':1/max(1,b-a)} for i, ((purpose,row),a,b) in enumerate(zip(stages,boundaries,boundaries[1:]))]
    motifs = []; events = []; first = {}; reference = None
    for k, clip in enumerate(chosen):
        q = rng_for(seed, 'motif', k)
        # A phrase may take one or two cycles. Short recordings play once per
        # cycle, with a written rest, instead of buzzing at a subsecond rate.
        cycle = unit * (2 if k == 2 and clip['seconds'] >= unit*2 else 1)
        span = min(clip['seconds'], cycle+.025)
        at, pitch, relation = source_window(clip, analysis.get(clip['id'], {}), span, q, reference)
        if k == 0: reference = pitch
        a = round(at*sr); b = min(clip['end_frame']-clip['start_frame'], a+round(span*sr))
        period = round(cycle*sr)
        fade = min(round(.025*sr), max(0,b-a-period)) if c['loop_activity'] else 0
        window = {'start_frame':a, 'end_frame':b, 'crossfade_frames':fade, 'repeat':bool(c['loop_activity'])}
        mid = 'motif-'+digest({'source':clip['cache_sha256'],'window':window,'cycle':period})[:16]
        technique = 'loop' if c['loop_activity'] else 'tape'
        if k and c['processing_intensity']:
            # Distinct voices can carry earlier processing families. The opening
            # phrase remains recognisable and later colour keeps its source range.
            technique = str(q.choice(['spectral','freeze','reverse','varispeed'])) if k == 2 or q.random()<c['processing_intensity'] else technique
        if k == 3 and c['loop_activity'] and q.random()<c['loop_activity']: technique='hits'
        template = event(seed, mid, sections[0]['section_id'], clip, 0, cycle, 'foreground', technique, c, chosen)
        template['transform'].update(read_window=window, cycle_frames=period,
            offset_frame=(b-a-fade-1) if technique=='reverse' else 0,
            speed=1., period_frames=min(period,b-a), phase_creep=0.,
            wet=min(.65,.25+c['processing_intensity']) if technique in ('spectral','freeze') else 0., operations=[])
        # Bit damage and other edits remain event-independent and bounded by
        # their existing controls; a theme's transform seed is reused on return.
        if k == 3 and c['bit_damage'] and q.random()<c['bit_damage']:
            template['transform']['operations']=[{'kind':'bitcrush','levels':4096}]
        template['transform']['hits_mask']=[1,1,0,1]
        template.update(motif_id=mid, gain=1., pitch_evidence=pitch,
            mixing={'target_dbfs':-25., 'min_gain_db':-24., 'max_gain_db':18.},
            harmonic_relation={'affinity':relation, 'method':'soft pitch-class pairing; no retuning'})
        template['space'].update(wet=0., tail_seconds=0., decay_seconds=0., width=c['stereo_width'])
        template['effects']={}
        if c['space_motion'] and k:
            template['effects']['delay']={'seconds':unit/8, 'taps':3, 'feedback':.38, 'wet':.3*c['space_motion']}
            template['space']['tail_seconds']=3*unit/8
        if c['space_motion'] and k in (1,2):
            template['effects']['reverb']={'seconds':1.2,'predelay_seconds':.02,'wet':.25*c['space_motion'],'seed':template['transform']['spectral_seed']}
            template['space']['tail_seconds']=max(1.2,template['space']['tail_seconds'])
        template['source_range']=source_span(clip,template['transform'])
        phase=[0,.5,.25,.75][k]*unit
        motifs.append({'motif_id':mid, 'source_id':clip['id'],'source_hash':clip['source_hash'],
            'source_range':template['source_range'],'read_window':copy.deepcopy(window),
            'cycle_frames':period,'entry_phase_seconds':phase,'technique':technique})
        levels=[row[k] for _,row in stages]; i=0; occurrence=0
        while i<len(stages):
            if not levels[i]: i+=1; continue
            begin=i
            while i+1<len(stages) and levels[i+1]>0: i+=1
            end=i+1; start=float(boundaries[begin]+phase); stop=float(boundaries[end])
            if not c['loop_activity']: stop=min(stop,start+(b-a)/sr)
            if stop<=start: i+=1; continue
            e=copy.deepcopy(template); eid=f'{mid}-{occurrence:02d}'; occurrence+=1
            e.update(event_id=eid, section_id=sections[begin]['section_id'], start=start, duration=stop-start,
                action='return' if mid in first else 'introduce', relation_to=first.get(mid))
            first.setdefault(mid,eid)
            e['role']='foreground' if max(levels[begin:end])>=.8 else 'countervoice'
            e['envelope']={'attack':min(.14*unit,e['duration']*.1),'release':min(.4*unit,e['duration']*.15),'shape':'sin2'}
            knots=[(start,levels[begin])]+[(float(boundaries[j]+unit*.5),levels[j]) for j in range(begin+1,end) if boundaries[j]+unit*.5<stop]+[(stop,levels[end-1]*.85)]
            level_curve=[[round((t-start)/(stop-start),8),v] for t,v in knots]
            pan=[0.,-.38,.35,.55][k]; motion=c['space_motion']
            e['pan']={'start':pan,'end':pan*(1-.8*motion) if occurrence%2 else -pan}
            tone=float(q.uniform(.6,1.)) if c['processing_intensity'] else 1.
            e['automation']={'version':VERSION, 'interpolation':'smoothstep', 'level':level_curve,
                'pan':points([e['pan']['start'],e['pan']['end']]), 'wet':points([0.,0.]),
                'bands':[points([1.,1.]), points([1.,tone,1.]), points([tone,1.,tone])],
                'crossovers_hz':[350.,min(1800.,sr*.35)]}
            e['decision'].update(origin='explicit-motif-direction', occurrence=occurrence,
                exact_phrase_reused=True, spans_sections=[s['section_id'] for s in sections[begin:end]])
            events.append(e); i+=1
    # Tiny explicit budgets retain the opening theme and its real return first.
    if len(events)>budget:
        events=sorted(events,key=lambda e:(e['motif_id']!=motifs[0]['motif_id'],-e['duration']))[:budget]
    events.sort(key=lambda e:(e['start'],e['event_id']))
    used={e['motif_id'] for e in events}; motifs=[m for m in motifs if m['motif_id'] in used]
    plan.update(events=events,sections=sections,process=arc,buses=[],rests=[],
        ending={'kind':'fade','seconds':min(2.,duration*.03)},master_gain=1.,mastering=master_settings())
    plan['development']={'version':VERSION,'mode':'motivic','pace':settings['development'].get('pace','moderate'),
        'arc':arc,'cast':motifs,'unit_seconds':unit,'section_boundaries_reset_audio':False,
        'origin':'explicit user direction; no inferred preference labels',
        'ensemble_memory':{'motifs':[m['motif_id'] for m in motifs[:2]],
            'relative_phase_seconds':[m['entry_phase_seconds'] for m in motifs[:2]],
            'rule':'Same phrases and phase relationship return together after the primary theme withdraws.'}}
    plan['musical_analysis']={'version':'pitch-evidence-1','materials':analysis}
    refresh_focus(plan)
    plan['decision_log'].append({'origin':'explicit-motif-direction','choice':'Exact phrases recur; continuing voices develop across section boundaries.','arc':arc})
    plan.pop('plan_id',None);plan['plan_id']=digest(plan)
    return plan
