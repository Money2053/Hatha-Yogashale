"""The bell and the two background sounds, made from plain sine waves and filtered noise."""
import numpy as np,subprocess,os;from scipy import signal
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../');SR=24000;enc=['-c:a','libmp3lame','-reservoir','0','-write_xing','0','-id3v2_version','0','-map_metadata','-1']
def put(y,f,br='48k'): subprocess.run(['ffmpeg','-loglevel','error','-y','-f','f32le','-ar','24000','-ac','1','-i','-','-ar','24000',*enc,'-b:a',br,f],input=y.astype(np.float32).tobytes(),check=True)
t=np.arange(576*420)/SR;b=sum(a*np.exp(-t/d)*np.sin(2*np.pi*174*m*t+p)*(1+.12*np.sin(2*np.pi*w*t)) for m,a,d,w,p in((1,1,4.2,.7,0),(1.004,.6,4,.5,1),(2.71,.32,2.4,1.1,2),(5.15,.10,1.1,1.7,.5)));b*=np.minimum(1,t/.012);b[-9600:]*=np.linspace(1,0,9600);put(b*.13/np.abs(b).max(),R+'nidra/bell.mp3')
put(np.zeros(576*40),R+'nidra/silence.mp3')
rng=np.random.default_rng(3);D=120;n=SR*D;t=np.arange(n)/SR;edge=np.clip(np.minimum(t,D-t)/7,0,1);edge=edge*edge*(3-2*edge);y=np.zeros(n)
for f,g in((110,1),(164.8,.55),(220,.6),(329.6,.18)):   # open fifth, slowly breathing
  for h,a in((1,1),(2,.42),(3,.24),(4,.13),(5,.07)):
    for d in(-.35,.35): y+=g*a*np.sin(2*np.pi*(f*h+d*h**.5)*t+rng.uniform(0,6.28))*(.72+.28*np.sin(2*np.pi*t/(17+3*h+f/40)+rng.uniform(0,6.28)))
os.makedirs(R+'public/nidra-sound',exist_ok=True);put(y*edge*.030/np.sqrt(np.mean(y**2)),R+'public/nidra-sound/drone.mp3','56k')
w=rng.standard_normal(n);lo=signal.sosfilt(signal.butter(2,[90,620],'band',fs=SR,output='sos'),w);hi=signal.sosfilt(signal.butter(1,[500,2400],'band',fs=SR,output='sos'),w);e=np.zeros(n)
x=0.
while x<D: p=rng.uniform(9,13);k=(t>=x)&(t<x+p);u=(t[k]-x)/p;e[k]=np.where(u<.38,(u/.38)**1.6,(1-(u-.38)/.62)**1.5);x+=p
y=lo/lo.std()*(.35+.65*e)+.5*hi/hi.std()*e**1.7;put(y*edge*.026/np.sqrt(np.mean(y**2)),R+'public/nidra-sound/waves.mp3','56k')
