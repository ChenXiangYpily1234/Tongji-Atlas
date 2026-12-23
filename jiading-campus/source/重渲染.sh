#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
bash 装配.sh
python3 -B 湖风.py
bash 成片.sh
python3 -B 核片.py
