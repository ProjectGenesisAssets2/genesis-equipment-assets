"""Synthetic public visualization frames. No game data or private inputs."""
import json
from pathlib import Path
import sys

def frame(size, players):
    return dict(version=1, turn=1, playersPerTeam=players, units=[
        dict(id=i+1, team=i%2, lane=(i//2)%3,
             x=(1 if i%2 else -1)*(1+(i//6)%50),
             z=60*((i//2)%3-1)+i//300-16)
        for i in range(size)
    ])

if __name__ == "__main__":
    root = Path(sys.argv[1])
    root.mkdir(parents=True, exist_ok=True)
    for players in (1, 3, 5):
        for size in (100, 500, 1000, 3000, 5000, 10000):
            data = frame(size, players)
            (root/f"{players}-{size}.json").write_text(json.dumps(data, separators=(",", ":")))
