"""Inference for the academic Fernandito simulator. No game or training on import."""
import json
from pathlib import Path
from dolly2_table_learning import RelativeLearner

class TablePolicy:
    """FCPA slots, 400 chips and BB=2. Supply all folded seats for this hand."""
    def __init__(self, folder, players):
        if not 2<=players<=10:raise ValueError('Expected 2 to 10 seats')
        self.n=players
        rows=json.loads((Path(folder)/f'relative-{players}.json').read_text())
        if not rows or any(row[0]!=players for row in rows):raise ValueError('Wrong table')
        self.policy=RelativeLearner.restore(rows)
    def decide(self, observation, seat, folded, legal):
        if seat not in range(self.n) or seat in folded:raise ValueError('Invalid seat')
        if not legal or not set(legal)<=set(range(4)):raise ValueError('Invalid FCPA menu')
        key=self.policy.observe(observation,self.n,set(folded),seat,legal)
        return self.policy.choose(key,None,False)
