"""Frozen experiment assignment. The second exam uses independent seeds."""
import os
FAMILY=os.getenv('FAMILY_SPLIT')=='1'
OFFSET=1000000000 if FAMILY else 0
ARMS=('acpc','memory','family','masked') if FAMILY else ('acpc','memory','blind')
MAIN,CONTROL=('family','masked') if FAMILY else ('memory','blind')
PAIRS=[(MAIN,'acpc'),(CONTROL,'acpc'),(MAIN,CONTROL)]
if FAMILY:PAIRS.extend([('family','memory'),('memory','acpc')])
