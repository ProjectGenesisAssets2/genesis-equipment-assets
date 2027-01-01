"""Frozen experiment assignment. The second exam uses independent seeds."""
import os
FAMILY=os.getenv('FAMILY_SPLIT')=='1'
OFFSET=1000000000 if FAMILY else 0
ARMS=('acpc','memory','family','masked') if FAMILY else ('acpc','memory','blind')
MAIN,CONTROL=('family','masked') if FAMILY else ('memory','blind')
PAIRS=[(MAIN,'acpc'),(CONTROL,'acpc'),(MAIN,CONTROL)]
if FAMILY:PAIRS.extend([('family','memory'),('memory','acpc')])

BLEND=os.getenv('BLEND_EXAM')=='1'
if BLEND:
    assert not FAMILY
    OFFSET=2000000000
    ARMS=('acpc','memory','family','blend')
    MAIN,CONTROL='blend','family'
    PAIRS=[(MAIN,ref) for ref in ARMS[:-1]]

def trace(bot):
    if not BLEND:return {}
    a,b,k,s=getattr(bot,'vote',(-1,-1,-1,'reference'))
    return dict(ini=a,rev=b,selected=k,source=s)
