#!/bin/bash
set -eu
cd "$(dirname "$0")"
VENV="$HOME/.fernandito-practica-007"
python3 -m venv "$VENV"
"$VENV/bin/python" -m pip install open_spiel==2.0.2 numpy==2.4.6 eval7==0.1.10
exec "$VENV/bin/python" server.py
