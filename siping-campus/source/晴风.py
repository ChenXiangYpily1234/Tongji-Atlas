"""晴风。D 大调，120 BPM，52 秒。"""
from pathlib import Path
from functools import lru_cache
import subprocess
from fractions import Fraction
import numpy as np
from scipy.signal import butter,sosfilt,resample_poly,fftconvolve
from scipy.io.wavfile import write
base=Path(__file__).resolve().parents[1]
folder=base/'材质/piano'
work=Path(__file__).resolve().parents[1]/'.work'
R=48000;N=52*R
rng=np.random.default_rng(1041)
music=np.zeros((N,2),'f')
air=np.zeros_like(music)
tau=2*np.pi
@lru_cache(None)
def src(key):
    file=folder/(['C','Ds','Fs','A'][key%12//3]+str(key//12-1)+'.mp3')
    x=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(file),'-t','6','-ac','2','-ar',str(R),'-f','f32le','-']),'<f4').reshape(-1,2)
    return x
@lru_cache(None)
def note(key):
    nearest=int(np.clip(round(key/3)*3,36,81))
    q=Fraction(2**((nearest-key)/12)).limit_denominator(840)
    a=resample_poly(src(nearest),q.numerator,q.denominator,axis=0)
    a=sosfilt(butter(2,6400,fs=R,output='sos'),a,axis=0)
    return (a/np.sqrt(np.mean(a[:18000]**2))).astype('f')
def piano(t,key,amp,duration):
    j=round((t+rng.uniform(-.005,.005))*R)
    sample=note(key)
    n=min(N-j,len(sample),int((duration+.31)*R))
    sec=np.arange(n)/R
    gate=np.sin(np.minimum(1,sec/.009)*np.pi/2)**2*np.sin(np.minimum(1,(sec[-1]-sec)/.31)*np.pi/2)**2
    music[j:j+n]+=sample[:n]*(gate*amp*rng.uniform(.95,1.05))[:,None]
def bow(t,key,amp,length,pan):
    j=round(t*R);n=min(int(length*R),N-j)
    u=np.arange(n)/R
    env=np.sin(np.pi*u/length)**1.65
    hz=440*2**((key-69)/12)
    for channel in range(2):
        f=tau*hz*(1.+(channel-.5)*.0026)
        v=f*u+.071*np.sin(31.4*u+pan)+rng.uniform(0,tau)
        y=np.sin(v)+.29*np.sin(2*v+.32)+.153*np.sin(3*v)+.052*np.sin(4*v+2)+.023*np.sin(5*v+.3)
        music[j:j+n,channel]+=env*y*amp*(1.+pan*(channel-.5))
# 120 BPM, 26 measures. D major, ninths left open.
voicings={
 'D': (38,54,57,62,64),'A/C#':(37,52,57,61,64),'Bm':(35,54,57,62,66),
 'G': (31,55,59,62,69),'Em':(40,55,59,62,66),'F#m':(42,52,57,61,66),
 'A':(33,52,57,61,71),'D/F#':(42,54,57,62,64),'As':(33,52,57,62,64)}
progression=('D A/C# Bm G  D/F# G Em A  D F#m G A  Bm D/F# G As  '
             'Em A  D A/C# Bm  G D/F# Em A  D').split()
# Each pair gives an eighth-note position and a MIDI pitch.
hook=[[(0,69),(1,74),(3,78),(5,76),(6,74)],
      [(0,73),(2,69),(3,71),(5,73),(7,76)],
      [(0,78),(2,76),(3,74),(5,71),(6,69)],
      [(0,67),(2,71),(4,74),(7,76)]]
melody=hook+[
 [(0,78),(1,76),(3,74),(5,69),(7,71)],[(0,74),(2,71),(3,69),(6,67)],
 [(0,64),(2,67),(3,71),(5,74),(7,76)],[(0,73),(3,69),(5,71),(6,73)],
 [(0,74),(2,69),(3,74),(5,78),(7,81)],[(0,78),(2,76),(3,73),(6,69)],
 [(0,71),(2,74),(4,79),(5,78),(7,74)],[(0,76),(3,73),(5,69),(7,73)],
 [(0,74),(3,71),(5,69),(6,66)],[(0,69),(3,66),(4,62),(7,66)],
 [(0,67),(2,69),(3,71),(6,74)],[(0,76),(3,74),(5,73),(7,69)],
 [(0,67),(3,71),(6,76)],[(0,76),(2,73),(5,69),(6,71),(7,73)],
 ]+hook[:3]+[
 [(0,79),(1,78),(3,74),(5,71),(7,74)],
 [(0,81),(2,78),(3,76),(5,74),(7,69)],[(0,71),(2,74),(3,76),(5,79),(7,78)],
 [(0,76),(2,73),(3,69),(4,71),(5,73),(7,76)],[(0,74),(2,69),(3,74)]]
assert len(melody)==len(progression)==26
def band(n,lo,hi):
    x=sosfilt(butter(2,[lo,hi],btype='bandpass',fs=R,output='sos'),rng.normal(size=n))
    return x/np.std(x)
def put(bus,t,x,vol,pan=0):
    i=round(R*t)
    bus[i:i+len(x)] += x[:,None]*vol*np.sqrt([1-pan,1+pan])
def string(t,k,v,life,pan,low=False):
    u=np.arange(int((life+.16)*R))/R
    f=440*2**((k-69)/12)*rng.uniform(.999,1.001)
    z=tau*f*(u+.00022*(1-np.exp(-u*87)))
    parts=[1,.46,.22,.17,.08] if low else [1,.61,.25,.08,.19,.09,.06,.04]
    x=sum(a*np.sin(z*j*(1+.000021*j*j)) * np.exp(-u*j*(1.8 if low else 3.1)) for j,a in enumerate(parts,1))
    if not low:x+=.12*band(len(x),1300,6400)*np.exp(-u*135)
    x*=np.minimum(1,u/.003)*np.exp(-38*np.maximum(u-life,0))
    put(rhythm if low else music,t,x,v,pan)
rhythm=np.zeros_like(music)
def kick(t,v):
    u=np.arange(int(.41*R))/R
    phase=tau*(54*u+2.28*(1-np.exp(-u*53)))
    x=np.sin(phase)*np.exp(-u*13.4)+.153*np.exp(-u*174)*band(len(u),1200,3600)
    put(rhythm,t,x*np.minimum(u*750,1),v)
def clap(t,v):
    u=np.arange(int(.235*R))/R
    for i in (-1,1):
        env=sum(np.exp(-149*np.maximum(u-d,0))*(u>d) for d in (0,.007,.021+i*.0011))
        x=(.48*band(len(u),820,3050)+.20*band(len(u),3800,8150))*(env+.84*np.exp(-u*22))
        x+=.76*np.sin(tau*194*u+1.75*(1-np.exp(-u*68)))*np.exp(-u*32)
        put(rhythm,t,x,v,.61*i)
def shaker(t,v,pan,decay):
    u=np.arange(round(R*.36))/R
    x=band(len(u),6470,14200)*(1-np.exp(-u*300))*np.exp(-decay*u)
    put(rhythm,t,x,v,pan)
for i,(symbol,mel) in enumerate(zip(progression,melody)):
    bar=2*i+.018
    ch=voicings[symbol]
    pond=16<=i<18
    last=i==25
    lift=18<=i<25
    gain=[.85,.8,.93,.9, .84,.83,.98,.94, 1.,.94,1.,.94, .89,.82,.85,.83,
          .71,.85, 1.02,1.,1., 1.05,1.04,.99,.92,.82][i]
    # Slightly delayed upstrokes and alternating sides give the rhythm a lilt.
    if not pond and not last:
        for off in ([0,1.5,2.5,3.5] if i%2==0 else [0,1,1.5,2.5,3]):
            t=bar+off*.5+(.013 if off%1 else 0)
            stroke=ch[1:] if off%1==0 else ch[1:][::-1]
            for j,k in enumerate(stroke):
                string(t+.010*j,k,.236*gain*(1 if off%1 else .84),.117 if off%1 else .2,.36 if off%1 else -.34)
        for b,k,dur in [(0,0,.48),(1.5,7,.17),(2,0,.29),(3.5 if i%2 else 3,12,.18)]:
            string(bar+.5*b,ch[0]+k,1.02*gain*(1 if k==0 else .77),dur,0,True)
        for j in ([0,1,2,3] if lift or i in [0,1,2,3,6,7,8,9,10,11,12,14,15] else [0,2]):
            kick(bar+j*.5,2.05*gain*(1 if j%2==0 else .75))
        if i!=12:
            for j in [1,3]:
                clap(bar+j*.5+.009,.563*gain)
        for j in range(8):
            shaker(bar+.25*j+rng.uniform(0,.012),(.265 if j%2 else .14)*gain,.34*(-1)**j,18 if j==7 and lift else 30+14*(1-j%2))
        if i in [3,7,11,15,20,24]:
            for j in range(3):clap(bar+1.618+j*.125,.136+j*.052)
    elif not last:
        for j in (0,2):kick(bar+j*.5,1.05)
        for j,k in enumerate([0,1,2,3,4,3,2,3]):
            string(bar+.25*j,ch[k]+(12 if k else 0),.42,.33,.45*(-1)**j)
        for j in [1,3,5,7]:shaker(bar+.25*j,.114,-.23,18)
    # Harmonic support and a rising string line on the way to the blossom walk.
    for j in range(4):
        piano(bar+.017*j,ch[j],gain*([.39,.24,.23,.19] if last else [.24,.105,.11,.12])[j],2.2 if last else .81)
        if i>=4:bow(max(0,bar-.55),ch[j]+(12 if j==0 else 0),(.174 if lift else .096),3.24,[-.07,.5,-.5,.21][j])
    for j,(tick,k) in enumerate(mel):
        t=bar+.25*tick+(.012 if tick%2 else .0)
        dur=((mel[j+1][0] if j+1<len(mel) else 8)-tick)*.217
        piano(t,k,(.56 if j==0 else .47)*gain,dur)
        if (lift or pond or i<4) and (j==0 or j==2):
            string(t,k+12,.251 if lift else .17,.31,-.11)
    if i in (0,4,8,18,21,25):
        shaker(bar,.29,.30,8.)
    if i==25:
        kick(bar,1.32)
        string(bar,38,1.14,.88,0,True)
        for j,k in enumerate([50,57,62,66,69,74,81]):
            string(bar+.033*j,k,.37,.64,.5*(j/3.-1))
# Early reflections and diffuse stereo tail.
for c in range(2):
    tt=np.arange(2*R)/R
    ir=rng.normal(0,1,len(tt))*np.exp(-tt*4.46)*np.minimum(1,tt/.053)
    ir[:1200]=0
    ir=sosfilt(butter(2,6100,fs=R,output='sos'),ir)
    ir=ir/np.linalg.norm(ir)*.169
    ir[1767+c*291]+=.087
    music[:,c]+=fftconvolve(music[:,c],ir.astype('f'))[:N]
music+=rhythm
music/=np.sqrt(np.mean(music**2,axis=0,keepdims=True))
time=np.arange(N)/R
def drift(hz):
    x=np.arange(0,53,1/hz)
    return np.interp(time,x,rng.uniform(.22,1.07,len(x)))
# Slow distant air and much faster local changes in the canopy.
gust=drift(.56)
waterline=np.interp(time,[0,25.9,26.5,28.5,30.9,31.5,33.,34.6,36,52],[0,0,.36,1.,1.1,.58,.46,.29,0,0])
for c in range(2):
    air[:,c]+=(.009+.012*gust)*band(N,79,275)
    breeze=.78*gust+.22*drift(1.82)
    air[:,c]+=breeze*drift(4.7)*(.020*band(N,335,760)+.012*band(N,752,3600))
    air[:,c]+=waterline*(.012*band(N,415,1520)+drift(10)*.016*band(N,2280,5840))
# Short and long calls with a changing interval and changing pitch per phrase.
for start,pan in [(.51,-.62),(3.96,.36),(10.21,.59),(20.3,-.39),(28.5,-.35),(43.1,.38),(46.27,-.57),(49.68,.53)]:
    freq=rng.uniform(1680,2910)
    pos=start
    for j in range(rng.integers(2,5)):
        length=rng.uniform(.089,.224)
        n=round(length*R);v=np.arange(n)/n
        f0=freq*rng.uniform(.89,1.2)
        phase=np.cumsum(f0*(1+.20*np.sin(rng.uniform(3.25,6.93)*v)+.034*np.sin(v*31)+rng.uniform(-.17,.17)*v))*tau/R
        wave=np.sin(v*np.pi)**1.83*(np.sin(phase)+.091*np.sin(phase*2))
        k=round(pos*R)
        air[k:k+n]+=rng.uniform(.019,.052)*wave[:,None]*[1-pan,1+pan]
        pos+=length+rng.uniform(.045,.164)
# Use the near wing's actual downstrokes. The glide intervals remain quiet.
flight=np.fromfile(work/'birds.bin','f').reshape(-1,12,8)
phase,opening=flight[:,0,5],flight[:,0,6]
for a,b,amp in [(8.03,9.47,.060),(48.03,50.10,.031)]:
    for i in range(round(a*60),round(b*60)):
        if np.cos(phase[i])<0 and np.sin(phase[i])>0>=np.sin(phase[i+1]):
            n=round(.139*R);k=round((i/60-.047)*R)
            wing=band(n,162,1140)+.4*band(n,1700,3580)
            wing*=np.sin(np.pi*np.arange(n)/n)**2
            air[k:k+n]+=amp*opening[i]*wing[:,None]*[1.,.86]
# Two takeoffs and two entries. Separate the body, spray and pitched water drops.
for at,pan,gain in [(32.,-.53,.094),(32.47,.46,.091),(33.65,.52,.136),(34.12,-.49,.137)]:
    n=round(1.42*R);k=round((at-.031)*R);t=np.arange(n)/R
    r=rng.uniform(6.6,9.2) if at<33 else rng.uniform(4.1,5.3)
    waves=np.interp(t,np.arange(0,1.6,.012),rng.uniform(.4,1.36,len(np.arange(0,1.6,.012))))
    body=.81*band(n,77,327)*np.exp(-r*1.8*t)+.6*band(n,472,1623)*np.exp(-r*t)
    spray=band(n,2350,8460)*np.exp(-r*.70*t)*.36
    sound=(body+spray)*waves*(1-np.exp(-34.*t))
    for j in range(440):
        delay=rng.exponential(.25)
        f0=rng.uniform(360,2460)*(1+delay*.37)
        begin=round(delay*R)
        m=min(n-begin,round(R*85/f0))
        if m<=0:continue
        u=t[:m]
        drop=np.sin(tau*f0*(u+u**2*2.96))*np.exp(-u*f0*.067)*(1-np.exp(-u*2460.))
        sound[begin:begin+m]+=rng.uniform(.045,.235)*drop*(.1+min(1,delay*14))*np.exp(-delay*.95)
    air[k:k+n]+=gain*sound[:,None]*[1.-pan,1.+pan]
for c in range(2):
    water=np.exp(-.61*(time-33.09)**2)
    air[:,c]+=(.020*band(N,580,3400)+.016*band(N,3000,8200))*water*drift(11.6)
    leaves=.63*np.exp(-.51*(time-43.8)**2)+np.exp(-.26*(time-46.8)**2)+.74*np.exp(-.43*(time-49.56)**2)
    air[:,c]+=leaves*drift(6.5)*(.017*band(N,355,1380)+.011*band(N,1490,6970))
    for k in range(430):
        pos=rng.uniform(42.28,51.93)
        u=np.arange(2450)/R
        x=band(len(u),1960,7990)*np.exp(-u*rng.uniform(61,128))*np.minimum(1,u*1120)
        i=round(pos*R)
        air[i:i+len(x),c]+=x*rng.uniform(.002,.014)*leaves[i]
# Weak, wide, outdoor early reflections soften distant calls and splashes.
for c in range(2):
    ir=band(R,410,3700)*np.exp(-np.arange(R)/R*10.4)
    ir[:1920]=0
    air[:,c]+=fftconvolve(air[:,1-c],ir/np.linalg.norm(ir)*.165)[:N]
mix=music+air*2.38
mix=sosfilt(butter(2,46,fs=R,btype='highpass',output='sos'),mix,axis=0)
gate=np.minimum(1,time/.017)*np.sin(np.pi*.5*np.clip((52-time)/1.06,0,1))**2
mix=.882*np.tanh(mix*.201)*gate[:,None]
air=sosfilt(butter(2,52,fs=R,btype='highpass',output='sos'),air,axis=0)
write(work/'环境声.wav',R,(.86*np.tanh(air*1.61)*gate[:,None]).astype('f'))
print('duration',len(mix)/R,'peak',np.max(np.abs(mix)),'rms',np.sqrt(np.mean(mix**2)))
write(work/'晴风.wav',R,mix.astype('f'))
