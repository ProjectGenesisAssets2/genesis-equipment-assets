"""011: recover missing shove diagnostics from exact 010 trajectories.

No training and no new candidate decisions. Private simulated cards are used
only by the retrospective auditor, never supplied to the policy or P02.
"""
import ast,csv,hashlib,json,pathlib,random,subprocess,collections
import numpy as np
import eval7
from poker_lab.game import HoldemState,GameSpec,Action
from dolly2_math_core import CARDS,equity_features

OUT=pathlib.Path('evidence');OUT.mkdir(exist_ok=True)
ROOT=pathlib.Path('frozen-source/research/p02-frozen')
manifest=json.loads((ROOT/'manifest.json').read_text())
assert manifest['source_commit']=='94920061e669c5e4399e08d69ebc21d87e184a31'
for name,expected in manifest['git_blob_sha1'].items():
    b=(ROOT/name).read_bytes();assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==expected

# Reuse exactly the archived public comparator and action bridge definitions.
# Select only these named declarations; never execute the training entry point.
def import_declarations(path,names):
    tree=ast.parse(pathlib.Path(path).read_text());selected=[]
    for node in tree.body:
        name=getattr(node,'name',None)
        if isinstance(node,ast.Assign) and len(node.targets)==1 and isinstance(node.targets[0],ast.Name):name=node.targets[0].id
        if name in names:selected.append(node)
    assert len(selected)==len(names)
    exec(compile(ast.Module(body=selected,type_ignores=[]),path,'exec'),globals())

import_declarations('scripts/dolly2_p02_pilot.py',{'WORKER','Rival','seed'})
import_declarations('scripts/dolly2_fullgame_bridge.py',{'menu','action_for_slot'})

def equity_against_actual(hole,opponent,board,sd):
    known=set(hole+opponent+board);deck=[c for c in range(52) if c not in known]
    rng=random.Random(sd);values=[];samples=256 if len(board)<5 else 1
    for _ in range(samples):
        runout=board+tuple(rng.sample(deck,5-len(board)))
        bc=[CARDS[c] for c in runout]
        a=eval7.evaluate([CARDS[c] for c in hole]+bc);b=eval7.evaluate([CARDS[c] for c in opponent]+bc)
        values.append(float(a>b)+.5*float(a==b))
    return float(np.mean(values))

with open('archived/hands.csv') as f:hands=list(csv.DictReader(f))
with open('archived/decisions.csv') as f:decisions=list(csv.DictReader(f))
byhand=collections.defaultdict(list)
for d in decisions:byhand[int(d['pair']),int(d['seat'])].append(d)
spec=GameSpec(stack=400,small_blind=1,big_blind=2);rival=Rival();rows=[];verified=0
try:
    for h in hands:
        pair,seat=int(h['pair']),int(h['seat']);ds=byhand[pair,seat];di=0
        assert int(h['deck_seed'])==seed('deck',pair)
        s=HoldemState.new(int(h['deck_seed']),spec);rival.reset(seed('p02',pair,1-seat));shot=None;response=None
        while not s.is_terminal():
            if s.current_player()==seat:
                d=ds[di];di+=1
                assert s.street==int(d['street']) and s._contributions[seat]==float(d['own']) and s._contributions[1-seat]==float(d['opponent'])
                slot=int(d['slot']);act=action_for_slot(s,slot)
                if slot==3:
                    assert shot is None
                    hole=tuple(sorted(s.deck[2*seat:2*seat+2]));opp=tuple(sorted(s.deck[2*(1-seat):2*(1-seat)+2]));board=tuple(sorted(s.deck[4:s._dealt]))
                    own=s._contributions[seat];rival_paid=s._contributions[1-seat]
                    shot=dict(pair=pair,seat=seat,street=s.street,own=own,opponent_paid=rival_paid,
                        fold_legal=rival_paid>own,pot_before=own+rival_paid,
                        uniform_equity_feature=float(equity_features(hole,board,1,64)[0]),
                        auditor_equity_vs_dealt_hand=equity_against_actual(hole,opp,board,seed('audit-equity',pair,seat)),
                        break_even_if_called_vs_fold=(400-own)/800,
                        hero_cards=' '.join(str(CARDS[c]) for c in hole),board=' '.join(str(CARDS[c]) for c in board))
            else:
                act=rival.act(s)
                if shot is not None:response=act.kind
            s.apply_action(act)
        assert di==len(ds) and s.returns()[seat]/2==float(h['net_bb']), (pair,seat,s.returns(),h)
        verified+=1
        if shot is not None:
            assert response in ('fold','call'),response
            shot.update(p02_response=response,net_bb=float(h['net_bb']),
                        realized_increment_vs_legal_fold_bb=float(h['net_bb'])+shot['own']/2 if shot['fold_legal'] else None)
            rows.append(shot)
        if verified%256==0:print('REPLAY_PROGRESS '+json.dumps(dict(hands=verified,shoves=len(rows))),flush=True)
finally:
    rival.close()
    if rows:
        with (OUT/'shoves.csv').open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

assert verified==2048 and len(rows)==733 and sum(r['net_bb'] for r in rows)==-7664
def summary(rr):
    if not rr:return dict(hands=0)
    return dict(hands=len(rr),net_bb=sum(r['net_bb'] for r in rr),
        uniform_equity_mean=float(np.mean([r['uniform_equity_feature'] for r in rr])),
        auditor_dealt_hand_equity_mean=float(np.mean([r['auditor_equity_vs_dealt_hand'] for r in rr])),
        break_even_if_called_vs_fold_mean=float(np.mean([r['break_even_if_called_vs_fold'] for r in rr])),
        below_called_break_even=sum(r['auditor_equity_vs_dealt_hand']<r['break_even_if_called_vs_fold'] for r in rr),
        fold_was_legal=sum(r['fold_legal'] for r in rr),
        realized_increment_vs_legal_fold_bb=sum(r['realized_increment_vs_legal_fold_bb'] for r in rr if r['realized_increment_vs_legal_fold_bb'] is not None))
report=dict(experiment='011',replayed_hands=verified,reproduced_net_bb=-11882,all_shoves=summary(rows),
    by_p02_response={k:summary([r for r in rows if r['p02_response']==k]) for k in ['fold','call']},
    called_by_street={str(st):summary([r for r in rows if r['p02_response']=='call' and r['street']==st]) for st in range(4)},
    limitations='Retrospective selected-shove audit, not a new policy evaluation. Dealt-hand equity is privileged diagnostic information, not an implementable player input. Called-only results omit profitable opponent folds; they do not justify disabling every shove. No causal claim that uniform equity alone explains all losses; no P02-specific strategy training.')
(OUT/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
print('SHOVE_REPLAY_RESULT '+json.dumps(report),flush=True)
