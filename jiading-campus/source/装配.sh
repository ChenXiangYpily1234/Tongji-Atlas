#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p ../.work
tar -xzf ../材质/园林与题字.tar.gz -C ../.work
ln -sf ../制作源码/light.metal ../.work/light.metal
ln -sf ../制作源码/wind.bin ../.work/wind.bin
clang++ -std=c++17 -O3 -fobjc-arc -framework Metal -framework Foundation render.mm -o ../.work/render
python3 -B 天光.py
python3 -B 校园.py
python3 -B 装配.py
python3 -B 分镜100.py
python3 -B 片名.py
