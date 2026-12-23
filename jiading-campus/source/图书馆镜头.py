"""图书馆专用镜头：入口、左转、电梯、7/8 层、14 层与济海俯瞰。"""
import csv, os
from pathlib import Path
from math import pi
import numpy as np

root = Path(__file__).resolve().parents[1]
work = root / '.work'
os.chdir(work)
fps = 30
frames, cuts, names = [], [], []
theta = -34*pi/180

def local_to_world(p):
    """Convert library-local (east, height, north) to campus coordinates."""
    x, h, z = np.asarray(p, float)
    c, s = np.cos(theta), np.sin(theta)
    return np.asarray((-174.55 + c*x - s*z, h, 232.1 + s*x + c*z), float)

def shot(name, seconds, a, b, target, end, mm, blur, exposure=1., focus=None,
         arc=(0, 0, 0), bend=.06, ident=55):
    start = len(frames)
    n = round(seconds * fps)
    cuts.append(start); names.append(name)
    u = np.linspace(0., 1., n, endpoint=False)[:, None]
    u = u - bend*np.sin(2*pi*u)/(2*pi)
    eye_local = (1-u)*np.asarray(a, float) + u*np.asarray(b, float) + 4*u*(1-u)*np.asarray(arc, float)
    aim_local = (1-u)*np.asarray(target, float) + u*np.asarray(end, float)
    eye = np.asarray([local_to_world(p) for p in eye_local])
    aim = np.asarray([local_to_world(p) for p in aim_local])
    ray = aim-eye
    yaw = np.unwrap(np.arctan2(ray[:, 0], ray[:, 2]))
    pitch = np.arctan2(ray[:, 1], np.hypot(ray[:, 0], ray[:, 2]))
    depth = np.linalg.norm(ray, axis=1) if focus is None else (1-u)*focus[0] + u*focus[1]
    cx, _, cz = (.65*eye + .35*aim).mean(0)
    area = max(91., np.linalg.norm(ray, axis=1).max()*2.32)
    for i in range(n):
        frames.append([*eye[i], yaw[i], pitch[i], mm, float(depth[i, 0]), blur,
                       exposure, (start+i)/fps, float(ident), cx, cz, area])

# 00–02.5 s 进入东侧共享大厅
shot('进入图书馆', 2.5, (-2., 2.7, -45.), (-2., 2.7, -12.),
     (0., 3.6, -20.), (-12., 3.0, -17.), 27., .00032, 1.02,
     focus=(28., 15.), arc=(0., .4, 0.))

# 02.5–04.5 s 左转，保持大厅与栏杆在画面内
shot('大厅左转找电梯', 2., (-2., 2.7, -12.), (-12., 2.8, -18.),
     (-8., 4.0, -2.), (-17., 3.0, -24.), 24., .00042, 1.02,
     focus=(18., 11.), arc=(-2.3, .2, 2.))

# 04.5–06.5 s 贴近电梯门
shot('找到电梯', 2., (-12., 2.8, -18.), (-16.2, 2.85, -23.6),
     (-17., 3.0, -25.8), (-17., 3.0, -22.0), 31., .0003, 1.02,
     focus=(11., 5.), arc=(0., 0., -1.))

# 06.5–08.0 s 进入电梯轿厢
shot('进入电梯', 1.5, (-16.2, 2.85, -23.6), (-17., 2.85, -20.1),
     (-14.72, 3.7, -20.65), (-14.72, 4.35, -20.65), 35., .00055, 1.02,
     focus=(5.8, 3.2), arc=(0., 0., .2))

# 08.0–10.0 s 白皙的手点击 14 楼
shot('白皙的手点击14楼', 2., (-17., 2.85, -20.1), (-17.05, 2.9, -20.0),
     (-14.72, 4.35, -20.65), (-14.72, 4.41, -20.65), 52., .0017, 1.03,
     focus=(3.1, 2.9), arc=(.15, 0., .05))

# 10.0–14.0 s 低层逐层升起，焦点落在阅览桌与书架
shot('一至六层逐层展示', 4., (-17., 3.4, -20.1), (-17., 28.0, -19.8),
     (1., 4.8, -2.), (2., 29.5, 1.), 28., .00135, 1.01,
     focus=(17., 20.), arc=(.6, 0., 0.))

# 14.0–19.0 s 七八层贯通中庭，放慢并强调栏杆、书架和阅览区
shot('七八层贯通中庭', 5., (-17., 29.0, -19.8), (-16.5, 39.6, -18.8),
     (2., 32.0, 2.), (5., 39.0, 5.), 25., .0018, 1.015,
     focus=(18., 17.), arc=(1.8, .6, 0.))

# 19.0–22.0 s 加速穿过九至十三层
shot('加速上升九至十三层', 3., (-16.5, 39.6, -18.8), (-16.2, 57.2, -18.0),
     (3., 42.0, 2.), (4., 60.0, 4.), 23., .00145, 1.02,
     focus=(18., 24.), arc=(-.5, 0., 0.))

# 22.0–25.0 s 到 14 层，打开视线俯瞰济海
shot('十四层俯瞰济海', 3., (-16.2, 57.2, -18.0), (0., 58.5, -32.0),
     (5., 61.0, 4.), (51., 25., -125.), 22., .00024, 1.03,
     focus=(20., 150.), arc=(1.5, .5, 1.))

cuts.append(len(frames))
assert len(frames) == 750, len(frames)
camera = np.asarray(frames, 'f')
for a, b in zip(cuts, cuts[1:]):
    camera[a:b, 3] = np.unwrap(camera[a:b, 3])
camera.tofile('camera.bin')
np.savetxt('keys.txt', np.concatenate([np.linspace(a, b-1, 3, dtype=int)
                                       for a, b in zip(cuts, cuts[1:])]), fmt='%d')
np.savetxt('cuts.txt', cuts, fmt='%d')
with (root/'制作源码'/'图书馆镜头表.csv').open('w', encoding='utf-8-sig', newline='') as f:
    out = csv.writer(f)
    out.writerow(['序号', '镜头', '起始秒', '结束秒', '首帧', '末帧', '焦距毫米'])
    for k, (a, b) in enumerate(zip(cuts, cuts[1:])):
        out.writerow([k+1, names[k], f'{a/fps:.3f}', f'{b/fps:.3f}', a+1, b, camera[a, 5]])
print('图书馆专用相机', len(frames), '帧，', len(cuts)-1, '镜头', flush=True)
