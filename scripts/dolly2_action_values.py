"""Exact heads-up action arithmetic, separate from probability estimation.

No function here estimates an opponent's range. In particular, callers must
not label uniform-range equity as calibrated equity conditional on a call.
"""
import math


def heads_up_shove_increment_vs_fold(*,pot_before,additional_risk,final_pot_if_called,
                                      fold_probability,equity_when_called,fold_is_legal):
    """EV(shove)-EV(fold), no rake, a single contestable heads-up pot.

    pot_before includes BOTH players' sunk contributions. Equity is expected
    pot share (ties included) conditional on the opponent CALLING this shove.
    A check is a different baseline and must not be silently replaced by fold.
    Caller guarantees the final pot has excluded unmatched returned chips.
    """
    if fold_is_legal is not True:raise ValueError('A legal fold baseline is required')
    vals=(pot_before,additional_risk,final_pot_if_called,fold_probability,equity_when_called)
    if not all(isinstance(v,(int,float)) and not isinstance(v,bool) and math.isfinite(v) for v in vals):
        raise ValueError('Finite numeric arguments required')
    if pot_before<0 or additional_risk<0 or final_pot_if_called<pot_before+additional_risk:
        raise ValueError('Inconsistent pot and risk')
    if not 0<=fold_probability<=1 or not 0<=equity_when_called<=1:
        raise ValueError('Probabilities must lie in [0,1]')
    return (fold_probability*pot_before+
            (1-fold_probability)*(equity_when_called*final_pot_if_called-additional_risk))


def _checks():
    f=heads_up_shove_increment_vs_fold
    args=dict(pot_before=3.,additional_risk=399.,final_pot_if_called=800.,fold_probability=.5,equity_when_called=.4,fold_is_legal=True)
    # Exact probability tree: fold with 1/2; win called with 1/5; lose with 3/10.
    # Terminal net payoffs are +2, +400, -400; fold baseline is -1.
    exact=.5*(2+1)+.2*(400+1)+.3*(-400+1)
    assert abs(f(**args)-exact)<1e-12 and f(**args)==-38.
    assert f(**dict(args,fold_probability=1))==3.
    assert f(**dict(args,fold_probability=0,equity_when_called=1))==401.
    assert f(**dict(args,fold_probability=0,equity_when_called=0))==-399.
    assert f(**dict(args,fold_probability=0,equity_when_called=.5))==1.
    for scale in (.01,50.,400.):
        scaled=dict(args,pot_before=args['pot_before']*scale,additional_risk=args['additional_risk']*scale,final_pot_if_called=args['final_pot_if_called']*scale)
        assert math.isclose(f(**scaled),f(**args)*scale,rel_tol=1e-12)
    for bad in [dict(fold_is_legal=False),dict(equity_when_called=1.01),dict(fold_probability=-.1),dict(pot_before=float('nan')),dict(final_pot_if_called=10)]:
        try:f(**dict(args,**bad))
        except ValueError:pass
        else:raise AssertionError(bad)
    # The unconditional 60% figure changes the sign; this illustrates why the
    # probability being conditioned on matters. It is not a P02 measurement.
    assert f(**dict(args,equity_when_called=.6))==42.
    return dict(exact_tree_increment=-38.,incorrect_unconditional_substitution_increment=42.,
                scale_invariance=True,invalid_inputs_rejected=True,
                limitation='Arithmetic unit tests only. No fold/call probability model fitted and no policy change approved.')


if __name__=='__main__':
    import json,pathlib
    result=_checks();out=pathlib.Path('evidence');out.mkdir(exist_ok=True)
    (out/'summary.json').write_text(json.dumps(result,indent=2)+'\n')
    print('ACTION_VALUE_RESULT '+json.dumps(result))
