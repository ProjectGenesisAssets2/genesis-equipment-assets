"""Independent ACPC pipes. Never share an opponent, a history, or a hand between processes."""
from concurrent.futures import ProcessPoolExecutor
import multiprocessing,csv,os
from flop_confirm_match import session

def task(args):
    arm,block,side=args
    rows=session(arm,block,side,125,15600000000)
    assert len(rows)==125 and all(r['decisions']==r['supervised'] for r in rows)
    print(arm,block,side,len(rows),flush=True)
    return rows

if __name__=='__main__':
    block=int(os.environ['BLOCK'])
    assert 0<=block<20
    args=[(arm,block,side) for arm in ('calibrated','restricted') for side in (0,1)]
    with ProcessPoolExecutor(4,mp_context=multiprocessing.get_context('spawn')) as pool:
        rows=[r for piece in pool.map(task,args) for r in piece]
    assert len(rows)==500 and len({r['digest'] for r in rows})==125
    with open(f"confirm-{block}.csv",'w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
