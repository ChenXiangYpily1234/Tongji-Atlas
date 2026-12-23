#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
python=python3
bash 装配.sh
"$python" 晴风.py
bash 出图.sh
bash 合成.sh
"$python" 核片.py | tee ../.work/成片校验.txt
echo "环境声版和配乐版位于 $(cd ../.work && pwd)/final.mp4 和 music.mp4"
