"""Fixed-data causal diagnostics; synthetic data only, no model export.

006 is not a repetition of the payoff scaling factorial. It tests exact
counterfactual labels and gradients, then isolates finite fitting from changing
self-play data. Execution/learning belongs on GitHub Actions only.
"""
import copy
import hashlib
import inspect
import json
import os
import pathlib
import platform
import random
import time
from collections import defaultdict

import numpy as np
import pyspiel
import torch
from open_spiel.python.pytorch import deep_cfr as dc

OUT = pathlib.Path('evidence')
OUT.mkdir(exist_ok=True)
torch.set_num_threads(1)
torch.set_num_interop_threads(1)
torch.use_deterministic_algorithms(True)
REPLICA = int(os.environ.get('REPLICA', '0'))
START = time.monotonic()


def reset(seed):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)


def digest(arrays):
    h = hashlib.sha256()
    for a in arrays:
        a = np.asarray(a)
        h.update(str(a.shape).encode())
        h.update(str(a.dtype).encode())
        h.update(a.tobytes())
    return h.hexdigest()


def emit(key, value):
    print(key + ' ' + json.dumps(value, allow_nan=False), flush=True)


OPTS = dict(policy_network_layers=(128, 128), advantage_network_layers=(128, 128),
            num_iterations=1, num_traversals=1, learning_rate=1e-3,
            batch_size_advantage=128, batch_size_strategy=128,
            memory_capacity=50000, policy_network_train_steps=1,
            advantage_network_train_steps=1, seed=70261, device='cpu')


def uniform(self, state, player):
    legal = state.legal_actions(player)
    p = np.zeros(self._num_actions)
    p[legal] = 1 / len(legal)
    return p.copy(), p


class Recorder(dc.DeepCFRSolver):
    _sample_action_from_advantage = uniform

    def __init__(self, game):
        super().__init__(game, **OPTS)
        self.frames = []
        self.records = []

    def _traverse_game_tree(self, state, player):
        self.frames.append(state)
        try:
            return super()._traverse_game_tree(state, player)
        finally:
            self.frames.pop()

    def _append_to_advantage_buffer(self, player, data):
        s = self.frames[-1]
        m = np.zeros(self._num_actions, dtype=np.float32)
        m[s.legal_actions()] = 1
        self.records.append((data.info_state.copy(), data.iteration.copy(),
                             data.advantage.copy(), m, self.pair, player))
        super()._append_to_advantage_buffer(player, data)


def exact_contracts():
    """Exercise installed traversal with a hand-verifiable terminal tree."""
    class Leaf:
        def __init__(self, value): self.value = value
        def is_terminal(self): return True
        def returns(self): return [self.value, -self.value]

    class Node:
        def is_terminal(self): return False
        def is_chance_node(self): return False
        def current_player(self): return 0
        def legal_actions(self, player=None): return [0, 2]
        def information_state_tensor(self, player=None): return [1., 0.]
        def child(self, action): return Leaf({0: -3., 2: 7.}[action])

    class Harness:
        _traverse_game_tree = dc.DeepCFRSolver._traverse_game_tree
        _num_actions = 4
        _iteration = 9
        def _sample_action_from_advantage(self, state, player):
            return None, np.array([.25, 0., .75, 0.])
        def _append_to_advantage_buffer(self, player, data): self.saved = data

    h = Harness()
    value = h._traverse_game_tree(Node(), 0)
    assert value == 4.5
    np.testing.assert_array_equal(h.saved.advantage, [-7.5, 0, 2.5, 0])
    assert np.dot([.25, 0, .75, 0], h.saved.advantage) == 0
    # Closed-form gradient of mean[t_i * (prediction-target)^2].
    x = torch.tensor([[1., -2.], [3., 4.]], requires_grad=True)
    y = torch.tensor([[2., 1.], [-1., 2.]])
    t = torch.tensor([[1.], [9.]])
    loss = torch.nn.functional.mse_loss(t.sqrt()*x, t.sqrt()*y)
    loss.backward()
    expected = 2*t*(x.detach()-y)/x.numel()
    torch.testing.assert_close(x.grad, expected)
    # Verify sampled minibatches preserve row identity, contrast inactive full batch.
    exp = dc.AdvantageMemory(np.array([0.], np.float32), np.array([0]), np.array([0.], np.float32))
    buf = dc.ReservoirBuffer.init(32, exp)
    for i in range(16):
        buf.append(dc.AdvantageMemory(np.array([i], np.float32), np.array([i]), np.array([10*i], np.float32)))
    sampled = buf.sample(8)
    assert np.array_equal(sampled.advantage[:, 0], sampled.info_state[:, 0]*10)
    before = copy.deepcopy(buf)
    reset(183731)
    buf.shuffle()
    broken = int(np.sum(buf.experience.advantage[:16, 0] != 10*buf.experience.info_state[:16, 0]))
    # Correct full-batch operation: one common permutation, then slice valid prefix.
    order = np.random.permutation(len(before))
    fixed = dc.AdvantageMemory(*(a[order].copy() for a in before.experience))
    assert np.array_equal(fixed.advantage[:, 0], fixed.info_state[:, 0]*10)
    return dict(traversal_value=value, advantages=h.saved.advantage.tolist(),
                exact_gradient=True, minibatch_alignment=True,
                inactive_fullbatch_misaligned_rows=broken,
                inactive_fullbatch_capacity=32, valid_fullbatch_rows=16,
                fullbatch_fix_verified=True,
                fullbatch_used_in_prior_trials=False)


def kuhn_exact():
    """Enumerate hidden states with counterfactual reach under uniform policy.

    Target: E[Q(h,a)-V(h)|I], weights chance times opponent reach, excluding
    traverser's own reach. No network output or noisy rollout defines the oracle.
    """
    g = pyspiel.load_game('kuhn_poker')
    grouped = defaultdict(list)

    def visit(s, target, reach):
        if s.is_terminal(): return s.returns()[target]
        if s.is_chance_node():
            return sum(p*visit(s.child(a), target, reach*p) for a,p in s.chance_outcomes())
        legal = s.legal_actions()
        cp = s.current_player()
        vals = np.array([visit(s.child(a), target, reach if cp == target else reach/len(legal)) for a in legal])
        v = float(vals.mean())
        if cp == target:
            regret = np.zeros(g.num_distinct_actions(), np.float32)
            regret[legal] = vals-v
            key = (target, s.information_state_string(target))
            grouped[key].append((reach, np.array(s.information_state_tensor(target), np.float32), regret))
        return v

    values = [visit(g.new_initial_state(), p, 1.) for p in range(2)]
    assert abs(sum(values)) < 1e-12
    x, y, keys = [], [], []
    for key, rows in sorted(grouped.items()):
        w = np.array([r[0] for r in rows])
        r = np.stack([r[2] for r in rows])
        x.append(rows[0][1]); y.append(np.average(r, axis=0, weights=w)); keys.append(key)
    x = np.asarray(x); y = np.asarray(y, np.float32)
    assert len(keys) == 12 and np.max(np.abs(y.mean(axis=1))) < 1e-6
    # Independently check installed Monte Carlo estimator against exact oracle.
    rec = Recorder(g)
    reset(183700)
    rec.pair = 0
    for i in range(2048):
        for p in range(2): rec._traverse_game_tree(g.new_initial_state(), p)
    lookup = {tuple(row): i for i,row in enumerate(x)}
    samples = defaultdict(list)
    for xx, _, yy, _, _, _ in rec.records: samples[lookup[tuple(xx)]].append(yy)
    checks = []
    for i in range(len(x)):
        a = np.stack(samples[i]); mean = a.mean(axis=0)
        se = a.std(axis=0, ddof=1)/np.sqrt(len(a))
        tolerance = 6*se + 1e-5
        assert np.all(np.abs(mean-y[i]) <= tolerance), (keys[i], mean, y[i], se)
        checks.append(dict(key=str(keys[i]), n=len(a), oracle=y[i].tolist(),
                           empirical=mean.tolist(), standard_error=se.tolist()))
    return x, y, dict(uniform_values=values, information_sets=len(x),
                      source_estimator_checks=checks, dataset_sha256=digest([x,y]))


def fit(x, y, it, mask, train_idx, test_idx, target_scale, input_scale, name):
    seed = 906100 + REPLICA
    reset(seed)
    net = dc.MLP(x.shape[1], [128,128], y.shape[1], None, seed)
    # Match solver constructor: MLP initialization followed by reset.
    net.reset()
    opt = torch.optim.Adam(net.parameters(), lr=1e-3)
    xt = torch.tensor(x/input_scale, dtype=torch.float32)
    yt = torch.tensor(y/target_scale, dtype=torch.float32)
    tt = torch.tensor(it, dtype=torch.float32).reshape(-1,1)
    rr = np.random.default_rng(600217)
    rows = []
    for step in range(1025):
        if step in (0,64,256,1024):
            with torch.no_grad(): pred = net(xt).numpy()*target_scale
            row = dict(dataset=name, target_scale=target_scale, replica=REPLICA, step=step,
                       prediction_hash=digest([pred]), max_abs_prediction=float(np.abs(pred).max()))
            for label,idx in [('train',train_idx),('test',test_idx)]:
                e = pred[idx]-y[idx]; m=mask[idx]
                row[label+'_legal_rmse'] = float(np.sqrt(np.sum(e*e*m)/m.sum()))
                row[label+'_weighted_mse'] = float(np.mean(it[idx,None]*e*e))
                truth=np.argmax(np.where(m, y[idx], -np.inf),axis=1)
                chosen=np.argmax(np.where(m, pred[idx], -np.inf),axis=1)
                row[label+'_argmax_agreement'] = float(np.mean(truth==chosen))
                row[label+'_oracle_action_loss'] = float(np.mean(y[idx,truth]-y[idx,chosen]))
            rows.append(row); emit('FIXED_FIT',row)
        if step==1024: break
        ids = rr.choice(train_idx, size=min(128,len(train_idx)),replace=False)
        opt.zero_grad()
        prediction = net(xt[ids])
        loss=torch.mean(tt[ids]*(prediction-yt[ids])**2)
        assert torch.isfinite(loss)
        loss.backward()
        assert all(p.grad is None or torch.isfinite(p.grad).all() for p in net.parameters())
        opt.step()
    return rows


def holdem_replay():
    params=dict(numPlayers=2, betting='nolimit', stack='400 400', blind='2 1',
                numRounds=4, firstPlayer='2 1 1 1', numSuits=4, numRanks=13,
                numHoleCards=2, numBoardCards='0 3 1 1', bettingAbstraction='fcpa')
    g=pyspiel.load_game('universal_poker',params)
    rec=Recorder(g)
    reset(183706)
    for pair in range(256):
        rec.pair=pair
        rec._iteration=1+pair//16
        for p in range(2): rec._traverse_game_tree(g.new_initial_state(),p)
    x,it,y,m,pair,player=map(np.asarray,zip(*rec.records))
    it=it[:,0]
    assert np.all(y[m==0]==0)
    assert np.max(np.abs((y*m).sum(axis=1)/m.sum(axis=1)))<1e-4
    # Domain-separated trajectory split, no same traversal in train/test.
    train=np.flatnonzero(pair%4!=0);test=np.flatnonzero(pair%4==0)
    assert set(pair[train]).isdisjoint(pair[test])
    dim=x.shape[1];assert (dim-106)%3==0
    offset=106+2*((dim-106)//3)
    scale=np.ones(dim,np.float32);scale[offset:]=400
    np.savez_compressed(OUT/'fixed_holdem_replay.npz',x=x,iteration=it,y=y,legal=m,pair=pair,player=player)
    report=dict(rows=len(x),train=len(train),test=len(test),feature_dim=dim,
                target_abs_max=float(np.abs(y).max()),dataset_sha256=digest([x,it,y,m,pair,player]),
                uniform_action_weighted_advantage_zero=True,
                heldout_note='Noisy single traversal targets; holdout MSE includes sampling variance. Not exact action-quality oracle.')
    return x,it,y,m,train,test,scale,report


reset(183700)
contracts=exact_contracts();emit('EXACT_CONTRACTS',contracts)
kx,ky,kr=kuhn_exact();emit('KUHN_REFERENCE',kr)
fits=[]
# Same exact payoff game at two unit scales. Argmax and optimal regret policy
# are unchanged by positive rescaling, making fitting failures causal evidence.
for units in (1.,400.):
    for normalize in (False,True):
        if units==1 and normalize:continue
        fits += fit(kx,ky*units,np.ones(len(kx))*16,np.ones_like(ky),
                    np.arange(len(kx)),np.arange(len(kx)),units if normalize else 1.,
                    np.ones(kx.shape[1]),'kuhn_exact_units_'+str(units))
x,it,y,m,tr,te,scale,hr=holdem_replay();emit('HOLDEM_REPLAY',hr)
for normalized_inputs in (False,True):
    for target in (1.,400.):
        fits += fit(x,y,it,m,tr,te,target,scale if normalized_inputs else np.ones(x.shape[1]),
                    'holdem_fixed_input_'+str(normalized_inputs))
source=pathlib.Path(inspect.getfile(dc)).read_bytes()
(OUT/'installed_deep_cfr.py').write_bytes(source)
report=dict(experiment='006',replica=REPLICA,source_sha256=hashlib.sha256(source).hexdigest(),
            platform=platform.platform(),processor=platform.processor(),torch=torch.__version__,
            cpu=pathlib.Path('/proc/cpuinfo').read_text().split('model name')[1].split('\n')[0],
            contracts=contracts,kuhn=kr,holdem=hr,fits=fits,seconds=time.monotonic()-START,
            limitations='No model export. Fixed-data fitting diagnostics are not competitive validation; no P02 or multiplayer strength claim. Kuhn train/test are the same exact table by design to measure capacity, not generalization.')
(OUT/'summary.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
emit('MATH_AUDIT_RESULT',report)
