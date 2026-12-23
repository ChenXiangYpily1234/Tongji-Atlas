#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
python=python3
old="$PWD/渲染"
mkdir -p ../.work
tar -xzf ../原片场景数据.tar.gz -C ../.work
"$python" -B 正门.py
"$python" -B 窗与球场.py
"$python" -B 庭院.py
"$python" -B 装配.py
"$python" 分镜.py
"$python" -B 枝叶.py
"$python" 水花.py
"$python" 天光.py
"$python" 片尾.py
ln -sf "$old/wind.bin" ../.work/wind.bin
ln -sf "$PWD/light.metal" ../.work/light.metal
clang++ -std=c++17 -O3 -fobjc-arc -framework Metal -framework Foundation render.mm -o ../.work/render
