"""逐帧解码视频，核对机位切换、黑帧、重复帧、音轨长度。"""
import json,os,subprocess
import numpy as np
from pathlib import Path
os.chdir(Path(__file__).resolve().parent.parent/'.work')
def capture(*args):
    return subprocess.check_output(args)
def check_file(name):
    info=json.loads(capture('ffprobe','-v','error','-show_streams','-show_format','-of','json',name))
    v,s=info['streams']
    print(info['format']['tags']['title'])
    print(*(v[i] for i in ['width','height','r_frame_rate','nb_frames','duration','codec_name','pix_fmt','color_space']))
    assert (v['width'],v['height'],v['r_frame_rate'],v['nb_frames'])==(3840,2160,'30/1','1560')
    assert (v['codec_tag_string'],v['pix_fmt'],v['color_space'],v['color_transfer'],v['color_primaries'])==('hvc1','yuv420p10le','bt709','bt709','bt709')
    assert all(float(t['duration'])==52 for t in (v,s,info['format']))
    assert s['channels']==2 and s['sample_rate']=='48000'
    print('声音',s['codec_name'],s['sample_rate'],'Hz',s['channels'],'声道',s['duration'],'秒')
    pcm=np.frombuffer(capture('ffmpeg','-nostdin','-v','error','-xerror','-i',name,'-vn','-f','f32le','-'),'<f4').reshape(-1,2)
    print('解码采样数与峰值',len(pcm),abs(pcm).max())
    assert abs(len(pcm)-2496000)<1024 and abs(pcm).max()<1.
    assert np.isfinite(pcm).all() and np.std(pcm)>.005
    stamp=capture('ffmpeg','-v','error','-xerror','-i',name,'-map','0:v:0','-c','copy','-f','hash','-hash','sha256','-')
    print('视频轨',stamp.decode().strip())
    return stamp
assert check_file('final.mp4')==check_file('music.mp4')
cuts=np.loadtxt('cuts.txt',dtype=int)
assert len(cuts)==25 and cuts[0]==0 and cuts[-1]==1560 and not np.any(cuts%15)
scene=set(cuts[1:-1])
lum=[];motion=[];last=None
with subprocess.Popen(['ffmpeg','-nostdin','-v','error','-xerror','-hwaccel','videotoolbox','-i','final.mp4','-an','-vf','scale=480:270:flags=fast_bilinear,format=gray','-f','rawvideo','-'],stdout=subprocess.PIPE) as decoder:
    while True:
        buf=decoder.stdout.read(480*270)
        if not buf:break
        frame=np.frombuffer(buf,'u1').astype('i2')
        lum.append(frame.mean())
        if last is not None:motion.append(abs(frame-last).mean())
        last=frame
    assert decoder.wait()==0
l=np.array(lum);m=np.array([0.]+motion)
print('解码总帧数',len(lum),'去除淡出部分后的亮度区间',np.round([l[0:1542].min(),l[0:1542].max()],2))
print('逐镜检查。首末帧、镜内最小与最大平均灰度差、切镜差')
for a,b in zip(cuts,cuts[1:]):
    w=m[max(1,a+1):min(1542,b)]
    print(f'{a+1:4} – {b:4}    {w.min():5.2f}   {w.max():5.2f}    {m[a]:6.2f}')
assert len(lum)==1560 and np.min(l[0:1542])>10
assert not (m[1:1542]==0).any()
print('镜头内最大帧差所在帧',max((round(float(m[i]),3),i+1) for i in range(1,1542) if i not in scene))

print('确认 24 个镜头，切点均落在 120 BPM 整拍上')
assert np.min(m[cuts[1:-1]])>4.
print('切镜处的最小平均灰度差',float(m[cuts[1:-1]].min()))
