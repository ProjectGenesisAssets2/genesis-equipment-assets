"""Local JSON lines. One child process per bot. Never expose directly to clients."""
import sys,json
from dolly041 import Table

def serve():
    bot=None
    for line in sys.stdin:
        try:
            req=json.loads(line)
            op=req.pop('op')
            if op=='init' and bot is None:
                bot=Table(**req)
                result=bot.checkpoint()
            elif bot is not None and op in ('begin','decide','finish','checkpoint'):
                result=getattr(bot,op)(**req)
            else:raise ValueError('Unknown operation')
            print(json.dumps(dict(ok=True,result=result),allow_nan=False),flush=True)
        except (TypeError,KeyError,ValueError,RuntimeError,IndexError,AttributeError,ArithmeticError):
            print('{"ok":false}',flush=True)
if __name__=='__main__':serve()
