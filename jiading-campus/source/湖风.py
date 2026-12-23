"""《湖风》 嘉定校园配乐。A 大调，4/4，120 BPM，32 小节。
在任意目录运行 python3 湖风.py，需 numpy、scipy、ffmpeg 及 ../材质/piano。
"""
from fractions import Fraction
from functools import lru_cache
from pathlib import Path
import subprocess
import numpy as np
from scipy.io.wavfile import write
from scipy.signal import butter, fftconvolve, resample_poly, sosfilt

base = Path(__file__).resolve().parents[1]
R, N = 48000, 64*48000
rng = np.random.default_rng(1219)
pi = np.pi
clock = np.arange(N)/R
band, drums, air = [np.zeros((N,2), 'f') for i in range(3)]

# 每个和弦依次记低音、三个内声部和最高的延伸音。
chords = {
    'A':(33,52,57,61,64), 'A/C#':(37,52,57,61,64),
    'E/G#':(32,52,56,59,64), 'E':(40,52,56,59,64), 'Es':(40,52,57,59,64),
    'F#m':(30,52,57,61,66), 'D':(38,54,57,62,64), 'D6':(38,54,57,59,62),
    'C#m':(37,52,56,59,64), 'Bm':(35,54,57,62,66), 'Bm7':(35,50,54,57,62),
}
changes = ('D E C#m F#m   A E/G# F#m Es  D A/C# Bm E   '
           'C#m F#m D6 Es   A E/G# F#m E   D C#m Bm7 E   F#m E D A/C#  Bm7 E  D A').split()
# 每个音用小节内的八分音符位置、MIDI 音高表示。主句在第 17 小节重现。
theme = [
    [(0,76),(3,73),(4,71),(5,69),(6,71),(7,73)],
    [(0,71),(3,68),(4,69),(5,71),(7,76)],
    [(0,78),(2,76),(3,73),(6,71),(7,69)],
]
tune = [
    [(0,69),(3,73),(4,76),(6,74)], [(0,71),(4,68),(6,69),(7,71)],
    [(0,73),(3,71),(4,68),(6,64)], [(0,66),(4,69),(5,71),(6,73)],
    *theme, [(0,71),(4,69),(6,68)],
    [(0,69),(3,73),(4,76),(6,78)], [(0,76),(2,73),(4,69),(6,68)],
    [(0,66),(2,69),(3,71),(5,73),(6,74)], [(0,71),(4,64),(7,68)],
    [(0,73),(4,71),(6,68)], [(0,69),(3,68),(4,66)],
    [(0,62),(3,66),(4,69),(6,71)], [(0,69),(3,68),(4,69),(5,71),(6,73),(7,74)],
    *theme, [(0,71),(2,73),(3,76),(5,80),(7,76)],
    [(0,81),(3,78),(4,76),(6,74)], [(0,76),(3,73),(4,71),(5,69),(6,68)],
    [(0,66),(2,69),(3,71),(5,73),(6,74),(7,78)],
    [(0,76),(3,73),(4,71),(6,68)],
    # 体育馆接入新的上行乐句，最后两小节回到钢琴。
    [(0,73),(2,76),(3,78),(5,81),(6,80)], [(0,76),(3,71),(4,73),(6,76)],
    [(0,78),(2,76),(4,74),(7,69)], [(0,73),(2,76),(4,81),(6,80)],
    [(0,78),(3,74),(5,71),(6,73)], [(0,76),(2,74),(3,73),(4,71),(6,68)],
    [(0,69),(3,73),(4,76),(6,74)], [(0,73),(2,71),(3,69)],
]
assert len(changes) == len(tune) == 32

def put(bus, at, x, gain, pan=0):
    i = round(R*at)
    n = min(len(x), N-i)
    bus[i:i+n] += x[:n,None]*gain*np.sqrt([1-pan,1+pan])

def sec(d):
    return np.arange(round(R*d))/R

def noise(n, lo, hi):
    a = sosfilt(butter(2,[lo,hi],fs=R,btype='bandpass',output='sos'),rng.standard_normal(n))
    return a/np.std(a)

@lru_cache(None)
def sample(k):
    path = base/'材质'/'piano'/(['C','Ds','Fs','A'][k%12//3]+str(k//12-1)+'.mp3')
    data = subprocess.check_output(['ffmpeg','-v','error','-i',str(path),'-t','4',
                                    '-ac','2','-ar',str(R),'-f','f32le','-'])
    stereo = np.frombuffer(data,'<f4').reshape(-1,2)
    # 部分钢琴采样的两轨反相，取主通道保留单声道播放时的音色。
    return stereo[:,np.argmax(stereo[:R//2].std(axis=0))]

@lru_cache(None)
def key(k):
    src = max(36,min(81,round(k/3)*3))
    cents = [-8,-8,-5,-3,-5,-2,-4,0,-1,1,-2,2,3,3,5,7][src//3-12]
    q = Fraction(2**((src-k+cents/100)/12)).limit_denominator(1450)
    y = resample_poly(sample(src),q.numerator,q.denominator)
    y = sosfilt(butter(2,8000,fs=R,output='sos'),y)
    return y/np.std(y[:R//4])

def piano(at,k,amp,d,pan=0):
    t = sec(d+.34)
    gate = np.minimum(t/.006,1)*np.cos(.5*pi*np.clip((t-d)/.34,0,1))**2
    put(band,at+rng.uniform(-.003,.003),key(k)[:len(t)]*gate,amp*rng.uniform(.963,1.037),pan)

def hz(k):
    return 440*2**((k-69)/12)

def pluck(at,k,amp,d,pan=0,bass=False):
    t = sec(d+.16)
    v = 2*pi*hz(k)*(t+.00018*(1-np.exp(-t*76)))
    partials = [1,.46,.23,.12,.09,.04] if bass else [1,.57,.18,.07,.18,.12,.04,.03,.04]
    x = sum(a*np.sin(v*j*(1+.000018*j*j))*np.exp(-t*(j**.82)*(1.16 if bass else 3.83))
            for j,a in enumerate(partials,1))
    if not bass:
        x += .13*noise(len(t),1200,6800)*np.exp(-t*103)
    x *= np.minimum(t/.003,1)*np.exp(-np.maximum(t-d,0)*46)
    put(drums if bass else band,at,x,amp,pan)

def chime(at,k,amp,pan):
    t = sec(1.45)
    v = 2*pi*hz(k)*t
    y = np.sin(v+.38*np.sin(v*2.002)*np.exp(-5*t))+.19*np.sin(v*3.97)*np.exp(-6*t)
    put(band,at,y*np.minimum(t/.004,1)*np.exp(-5*t),amp,pan)

def strings(at,k,amp,d,pan):
    t = sec(d+.88)
    gain = np.sin(.5*pi*np.clip(t/.55,0,1))*np.cos(.5*pi*np.clip((t-d)/.88,0,1))
    for side in [-1,1]:
        f = hz(k)*(1+side*.0029+rng.uniform(-.001,.001))
        v = 2*pi*f*t + .108*np.sin(2*pi*rng.uniform(4.8,5.3)*t)+rng.uniform(0,2*pi)
        y = sum(a*np.sin(v*j) for j,a in enumerate([1,.42,.27,.13,.07,.063,.026],1))
        put(band,at,y*gain,amp,pan+side*.39)

def kick(at,v):
    t = sec(.49)
    x = np.sin(2*pi*(55*t+2.48*(1-np.exp(-t*51))))*np.exp(-11*t)
    x += .11*noise(len(t),950,3550)*np.exp(-167*t)
    put(drums,at,x*np.minimum(1,t/.0016),v)

def snare(at,v):
    t = sec(.33)
    body = np.sin(2*pi*198*t+2.35*(1-np.exp(-t*68)))*np.exp(-t*29)
    put(drums,at,body,v)
    for side in [-1,1]:
        env = sum(np.exp(-158*np.maximum(t-i,0))*(t>i) for i in (0,.009,.019+side*.001))
        x = (.49*noise(len(t),1030,3400)+.27*noise(len(t),3450,8100))*(env+.79*np.exp(-t*21))
        put(drums,at,x,v,side*.54)

def hat(at,v,pan,decay):
    t = sec(1.85 if decay<8 else .36)
    x = noise(len(t),6400,15300)+.28*noise(len(t),3800,7800)
    put(drums,at,x*(1-np.exp(-t*350))*np.exp(-decay*t),v,pan)

for i,(symbol,notes) in enumerate(zip(changes,tune)):
    bar = 2*i+.007
    ch = chords[symbol]
    verse, lake, lift = 4<=i<12, 12<=i<16, 16<=i<30
    level = [.87,.79,.77,.83, .98,.91,.95,.9, .99,.95,.92,.81,
             .69,.66,.71,.83, 1.08,1.,1.,1., 1.1,1.,.97,.94, 1.05,1.02,.99,1.02,.94,.9, .86,.80][i]
    for j,(pos,k) in enumerate(notes):
        at = bar+pos*.25+(.007 if pos%2 else 0)
        dur = ((notes[j+1][0] if j+1<len(notes) else 8)-pos)*.23
        v = level*(.56 if j==0 else .48 if pos%2==0 else .425)
        piano(at,k,v,dur,.035)
        if lift and (pos%2==0 or j==1):
            piano(at+.007,k-12,v*.38,dur,-.22)
        if lift or j==0 or (lake and j==1):
            chime(at+.014,k+12,v*(.47 if lift else .29),.47*(-1)**i)
    if lift:
        # 由中声部接住主旋律的长音，最后两小节向上行。
        pair = [(61,64),(64,68),(66,61),(59,64),(62,66),(64,68),(69,66),(68,71),
                (69,73),(68,71),(66,69),(64,69),(62,66),(64,68)][i-16]
        for n,k in enumerate(pair):
            strings(bar-.23+n,k,.172,.94,-.29)
    # 一层持续的弦乐，配合分解和弦。湖面只留钢琴和短小的泛音。
    for j,k in enumerate(ch[:4]):
        piano(bar+.014*j,k+12 if k<36 else k,
              level*[.29,.14,.125,.116][j],1.7 if lake or i>=30 else .86,-.2+.1*j)
        if i<31:
            strings(max(0,bar-.27),k+12 if j==0 else k,
                    .122 if lift else .082 if verse else .065,1.99,[-.08,.38,-.33,.1][j])
    if not (lift or verse):
        for p,j in enumerate([1,2,3,4,3,2,3],1):
            if i==31 and p>3: break
            at = bar+p*.25+rng.uniform(.001,.01)
            if lake or i>=30:
                piano(at,ch[j],.162 if p in [1,4] else .121,.44,-.31 if p%2 else .24)
            else:
                pluck(at,ch[j],.29,.34,.43*(-1)**p)
    if verse or lift:
        for p in ([0,2,3,5,6,7] if lift else [0,3,5,6]):
            up = p%2
            for j,k in enumerate(ch[1:][::-1] if up else ch[1:]):
                pluck(bar+p*.25+.009*j+.01*up,k,.214 if lift else .185,.116 if up else .208,
                      .68 if up else -.68)
        root = ch[0]
        for p,k,d in [(0,root,.57),(3,root+12,.15),(4,root,.32),(6,root+7,.19)]:
            if i==11 and p>4: break
            pluck(bar+p*.25,k,level*(1.12 if p in [0,4] else .72),d,bass=True)
        for p in ([0,2,4,6] if lift else [0,3,4] if i%2 else [0,4,7]):
            if i==11 and p>4: break
            kick(bar+p*.25,level*(2.3 if p in [0,4] else 1.55))
        for p in [2,6]:
            if i==11 and p==6: break
            snare(bar+p*.25+.008,level*.53)
        for p in range(8):
            if i==11 and p>4: break
            hat(bar+p*.25+rng.uniform(0,.008),level*(.208 if p%2 else .127),
                .37*(-1)**p,17 if p==7 and lift else 32+11*(1-p%2))
    if lift and i in [17,18,21,22]:
        snare(bar+1.139,.091)
        hat(bar+1.626,.127,.68,36)
    if i in [0,2,3,30,31]:
        pluck(bar,ch[0],.91,.94,bass=True)
        kick(bar,1.32)
    if i in [2,3,30]:
        for p in [1,3,5,7]:
            hat(bar+p*.25,.139,.34*(-1)**(p//2),26)
    if i in [3,7,15,19,23,25,29]:
        for p,v in [(5.5,.127),(6.5,.145),(7,.207),(7.5,.275)]:
            snare(bar+.25*p,v)
    if i in [4,8,16,20,24,26,30]:
        hat(bar,.211,.23,3.6)
    if i==31:
        for j,k in enumerate([45,52,57,61,64,69,76,81]):
            pluck(bar+.039*j,k,.27,.68,(j-3)*.15)

# 乐句转换时加入立体声气流。水面段落以低频的风声、细浪和远处两声鸟鸣衬托钢琴。
for side in [-1,1]:
    for end in [8,16,32,42,48,54,60]:
        t = sec(1.47)
        y = .47*noise(len(t),1850,5100)+.33*noise(len(t),5200,12300)
        put(air,end-1.32,y*np.interp(t,[0,1.28,1.47],[0,1,0])**3,.17,.8*side)
    wind = np.interp(clock,np.arange(66),rng.uniform(.3,1,66))
    shore = np.interp(clock,[0,22.7,25,29.6,32,64],[0,0,1,.89,0,0])
    waves = np.interp(clock,np.arange(0,65,.08),rng.uniform(.16,1,813))
    air[:,(side+1)//2] += wind*(.015*noise(N,145,430)+.013*noise(N,600,2170))
    air[:,(side+1)//2] += shore*(.032*noise(N,480,1820)+waves*.033*noise(N,1870,6400))
for at,pan in [(.61,-.42),(3.09,.59),(24.91,.58),(27.42,-.27),(57.54,-.46)]:
    for j in range(3):
        t = sec(rng.uniform(.098,.184))
        r = t/t[-1]
        phase = np.cumsum(rng.uniform(2050,2670)*(1+.19*np.sin(5*r+j)+.03*np.sin(39*r)))*2*pi/R
        put(air,at,np.sin(pi*r)**1.7*np.sin(phase),.038,pan)
        at += t[-1]+rng.uniform(.04,.113)

# 短早反射与扩散尾音，保留底鼓和低音的瞬态。
for c in [0,1]:
    t = sec(2.38)
    ir = noise(len(t),190,6620)*np.exp(-t*3.98)*np.minimum(t/.072,1)
    ir[:1200] = 0
    ir *= .268/np.linalg.norm(ir)
    ir[1540+471*c] += .103
    ir[3228-316*c] += .074
    ir[round((.375+.125*c)*R)] += .105
    band[:,c] += fftconvolve(band[:,c],ir.astype('f'))[:N]
# 三个桨叶约每 0.84 秒换边，入水次序与人物动画的相位一致。
for beat in range(5):
    for seat in range(3):
        at = 26-.195+.84*beat+.05*seat
        pan = .44-.4*seat-.029*beat
        t = sec(.56)
        splash = (.5*noise(len(t),260,930)+.31*noise(len(t),1040,4770))*np.minimum(1,t/.018)
        splash *= np.exp(-8*t)+.42*np.exp(-abs(t-.365)*28)
        put(air,at,splash,.139 if beat%2 else .092,pan)
        for drop in range(12):
            u = sec(.071)
            pitch = rng.uniform(610,2240)
            ring = np.sin(2*pi*pitch*(u+2.52*u*u))*np.exp(-u*79)*np.minimum(1,u/.002)
            put(air,at+rng.uniform(.302,.537),ring,.029,pan+rng.uniform(-.16,.16))
# 旗布和临湖的风声各自作短促起落，保留钢琴的声像。
for start,duration,level in [(4.27,2.5,.046),(53.8,3.83,.057)]:
    for side in [-1,1]:
        t=sec(duration)
        body=noise(len(t),173,518)+.47*noise(len(t),1150,4650)
        swelling=np.sin(pi*t/duration)**2*(.7+.28*np.sin(4.72*t+.49*side))
        put(air,start,body*swelling,level,side*.84)
mix = sosfilt(butter(2,34,btype='highpass',fs=R,output='sos'),band+drums+air,axis=0)
gate = np.minimum(1,clock/.012)*np.sin(.5*pi*np.clip((64-clock)/1.04,0,1))**2
mix = .865*np.tanh(mix*.26)*gate[:,None]
write(base/'湖风.wav',R,np.rint(mix*32767).astype('<i2'))
print('duration',len(mix)/R,'peak',abs(mix).max(),'rms',mix.std(axis=0))
