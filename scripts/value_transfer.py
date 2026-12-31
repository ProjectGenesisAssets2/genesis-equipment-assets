"""Recompute transfer checks from committed results. Does not trigger evaluations."""
from pathlib import Path
import json

root = Path(__file__).resolve().parents[1]/'research'/'dolly-value'


def read(name):
    return json.loads((root/name).read_text())


def direction(interval):
    mean, low, high = interval
    assert low <= mean <= high
    if low > 0:
        return 'positive'
    if high < 0:
        return 'negative'
    return 'unresolved'


def external(entry):
    r = entry['summary']
    if not r['complete'] or r['completed'] != 10000 or r['verified_sessions'] != 100:
        return 'incomplete'
    return direction(entry['independent_delta_welch'])


def main():
    result = {}
    verified = read('verification.json')
    for i, model in enumerate(('value', 'risk', 'call'), 1):
        trial = read('v'+str(i)+'/results.json')
        assert len(trial)==33
        contrasts = {}
        for key, hands in [('primary',54000),('unseen',27000),('holdem',10000),('duel',10000)]:
            assert trial[key][model]['hands']==trial[key]['downside']['hands']==hands
            delta=trial[key]['downside'][model+'_minus_arm']
            contrasts[key]=dict(delta=delta,sign=direction(delta))
        result[model]=dict(
            paired_vs_downside=contrasts,
            primary_transfer_supported=contrasts['holdem']['sign']=='positive',
            slumbot='untested')
    history=read('archives.json')
    result['archived_vs_final']={k:external(history[k]) for k in ('ev','down')}
    line=read('line.json')
    synthetic=direction(line['dev']['incremental_bb100'])
    archived=direction(line['downside']['incremental_bb100'])
    result['call_diagnostic']=dict(synthetic=synthetic,archive=archived,
        sign_reversal={synthetic,archived}=={'positive','negative'})
    result['pooled_value_vs_downside']={k:direction(d['value_minus_downside'])
                                         for k,d in verified['pooled'].items()}
    return result


if __name__=='__main__':
    print(json.dumps(main(),indent=2))
