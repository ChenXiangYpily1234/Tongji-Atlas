"""逐帧解码视频，核对机位切换、黑帧、重复帧、音轨长度。"""
import json,os,subprocess
import numpy as np
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
from PIL import Image
import csv
def capture(*args):
    return subprocess.check_output(args)
def check_file(name):
    info=json.loads(capture('ffprobe','-v','error','-show_streams','-show_format','-of','json',name))
    v,s=info['streams']
    print(info['format']['tags']['title'])
    print(*(v[i] for i in ['width','height','r_frame_rate','nb_frames','duration','codec_name','pix_fmt','color_space']))
    assert (v['width'],v['height'],v['r_frame_rate'],v['nb_frames'])==(3840,2160,'30/1','1920')
    assert (v['codec_tag_string'],v['pix_fmt'],v['color_space'],v['color_transfer'],v['color_primaries'])==('hvc1','yuv420p10le','bt709','bt709','bt709')
    assert float(v['duration'])==64 and abs(float(s['duration'])-64)<.024
    assert s['channels']==2 and s['sample_rate']=='48000'
    print('声音',s['codec_name'],s['sample_rate'],'Hz',s['channels'],'声道',s['duration'],'秒')
    pcm=np.frombuffer(capture('ffmpeg','-nostdin','-v','error','-xerror','-i',name,'-vn','-f','f32le','-'),'<f4').reshape(-1,2)
    print('解码采样数与峰值',len(pcm),abs(pcm).max())
    assert abs(len(pcm)-3072000)<1024 and abs(pcm).max()<1.
    assert np.isfinite(pcm).all() and np.std(pcm)>.005
    stamp=capture('ffmpeg','-v','error','-xerror','-i',name,'-map','0:v:0','-c','copy','-f','hash','-hash','sha256','-')
    print('视频轨',stamp.decode().strip())
    return stamp
film='../嘉园湖风·同济大学嘉定校区.mp4'
check_file(film)
with open('镜头表.csv',encoding='utf-8-sig') as f:cuts=np.array([int(r[4])-1 for r in list(csv.reader(f))[1:]]+[1920])
marks=list((cuts[:-1]+cuts[1:])//2);marks[-1]=1875
sheet=Image.new('RGB',(2400,1350))
assert len(cuts)==26 and cuts[0]==0 and cuts[-1]==1920 and not np.any(cuts%15)
scene=set(cuts[1:-1])
lum=[];motion=[];last=None
with subprocess.Popen(['ffmpeg','-nostdin','-v','error','-xerror','-hwaccel','videotoolbox','-i',film,'-an','-vf','scale=480:270:flags=fast_bilinear,format=rgb24','-f','rawvideo','-'],stdout=subprocess.PIPE) as decoder:
    while True:
        buf=decoder.stdout.read(480*270*3)
        if not buf:break
        if len(lum) in marks:
            j=marks.index(len(lum));sheet.paste(Image.frombytes('RGB',(480,270),buf),(480*(j%5),270*(j//5)))
        frame=np.asarray(Image.frombytes('RGB',(480,270),buf).convert('L'),dtype='i2')
        lum.append(frame.mean())
        if last is not None:motion.append(abs(frame-last).mean())
        last=frame
    assert decoder.wait()==0
l=np.array(lum);m=np.array([0.]+motion)
print('解码总帧数',len(lum),'去除淡出部分后的亮度区间',np.round([l[0:1901].min(),l[0:1901].max()],2))
print('逐镜检查。首末帧、镜内最小与最大平均灰度差、切镜差')
for a,b in zip(cuts,cuts[1:]):
    w=m[max(1,a+1):min(1901,b)]
    print(f'{a+1:4} – {b:4}    {w.min():5.2f}   {w.max():5.2f}    {m[a]:6.2f}')
assert len(lum)==1920 and np.min(l[0:1901])>10
assert not (m[1:1901]==0).any()
print('镜头内最大帧差所在帧',max((round(float(m[i]),3),i+1) for i in range(1,1901) if i not in scene))

print('确认 25 个镜头，切点均落在 120 BPM 整拍上')
assert np.min(m[cuts[1:-1]])>4.
print('切镜处的最小平均灰度差',float(m[cuts[1:-1]].min()))

sheet.save('成片抽帧.jpg',quality=94)

# 重点地标按空间分组，标注每段的起始时间，方便在原片定位。
from PIL import ImageDraw,ImageFont
fonts=Path('/System/Library/Fonts/Supplemental')
chinese=ImageFont.truetype(str(fonts/'Songti.ttc'),28,index=6)
en=ImageFont.truetype(str(fonts/'Baskerville.ttc'),23)
sub=ImageFont.truetype(str(fonts/'Songti.ttc'),41,index=6)
ink=(242,239,221);gold=(227,191,124)
guide=Image.new('RGB',(2060,1120),(16,37,45))
draw=ImageDraw.Draw(guide)
draw.text((40,57),'嘉园湖风   /   同济大学嘉定校区',font=sub,fill=ink,anchor='lm')
draw.text((2020,59),'JIADING     /     TONGJI UNIVERSITY                                      4K     ·     01′04″',font=en,fill=gold,anchor='rm')
for j,(idx,name) in enumerate([(14,'同心楼'),(15,'同德楼'),(16,'济人楼'),(17,'济事楼'),
                                (9,'嘉定校区图书馆'),(19,'满天星广场'),(21,'南北田径场'),(23,'羽毛球馆'),
                                (3,'嘉园广场 · 风中旗帜'),(12,'济海 · 三人划桨'),(24,'艺嘉楼 · 西侧大草坪'),(8,'中央大道 · 仰望星空')]):
    n=idx-1
    x,y=40+j%4*500,111+j//4*332
    sx,sy=n%5*480,n//5*270
    guide.paste(sheet.crop((sx,sy,sx+480,sy+270)),(x,y))
    draw.text((x+2,y+298),name,font=chinese,fill=ink,anchor='lm')
    draw.text((x+479,y+298),f'00 : {cuts[n]/30:04.1f}',font=en,fill=gold,anchor='rm')
guide.save('../../地点索引.jpg',quality=96,subsampling=0)
