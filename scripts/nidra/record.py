"""Records the calm voices. Needs sherpa-onnx, the Kokoro model (Apache 2.0), a Whisper model for checking, and ffmpeg; run in the folder that holds them.
usage: record.py nidra|coach female|male"""
import sys,os,json,re,subprocess,difflib,hashlib;sys.path[:0]=['/home/claude/hatha-yogashale/scripts/nidra','/home/claude/tts'];os.chdir('/home/claude/tts')
from calm import *;import script;from scipy import signal
from fractions import Fraction
what,who=sys.argv[1:3]
# styles that are blended, accent, and a small change of pitch and body size, so that the voice sounds younger or older
V={'female':({'nicole':.45,'emma':.55},'gb',1),'male':({'nicole':.25,'onyx':.75},'us',1),
 'f20':({'nicole':.3,'bella':.35,'sarah':.35},'us',1.05),'f30':({'nicole':.35,'isabella':.65},'gb',1),'f50':({'nicole':.3,'isabella':.35,'emma':.35},'gb',.88),
 'm20':({'nicole':.2,'echo':.8},'us',1.09),'m30':({'nicole':.25,'michael':.75},'us',1),'m50':({'nicole':.2,'george':.8},'gb',.86)};PS=V[who][2];FR=Fraction(PS).limit_denominator(50)
blends({k:v[0] for k,v in V.items()});T=tts(V[who][1]);SR=24000
exec(open('asr.py').read().split("T=json.load")[0]);W={'2':'two','3':'three','4':'four','5':'five','6':'six','8':'eight','15':'fifteen','30':'thirty'}
def hear(y):
  a=signal.resample_poly(y,2,3).astype(np.float32);a=np.concatenate([np.zeros(3200,np.float32),a,np.zeros(8000,np.float32)]);s=r.create_stream();s.accept_waveform(16000,a);r.decode_stream(s);return s.result.text
NUM={str(i+1):w for i,w in enumerate('one two three four five six seven eight nine ten eleven'.split())}
nrm=lambda x:re.sub(r'[^a-z ]','',re.sub(r'\d+',lambda m:NUM.get(m[0],m[0]),x.lower()).replace('’','').replace("'",'').replace('-',' ')).split()
def score(a,b): b=re.sub('waste$','waist',b.lower().strip(' .!'));a,b=''.join(nrm(a)),''.join(nrm(b));return difflib.SequenceMatcher(None,a,b).ratio()
def trim(y):
  e=np.sqrt(np.convolve(y**2,np.ones(240)/240,'same'));k=np.nonzero(e>.006)[0]
  if not len(k): return y
  y=y[max(0,k[0]-500):k[-1]+1400].copy();n=300;y[:n]*=np.linspace(0,1,n);y[-1200:]*=np.linspace(1,0,1200)**2;return y
rng=np.random.default_rng(7);n=int(SR*1.3);ir=rng.standard_normal(n)*np.exp(-np.arange(n)/(SR*.26));ir=signal.sosfilt(signal.butter(2,[250,3200],'band',fs=SR,output='sos'),ir);ir[:int(SR*.018)]=0;ir/=np.sqrt((ir**2).sum())
def warm(y,tail=True):
  """Softer top, fuller low middle, even loudness, and a little of the sound of a quiet room."""
  lo=signal.sosfilt(signal.butter(1,260,'low',fs=SR,output='sos'),y);hi=signal.sosfilt(signal.butter(1,4200,'high',fs=SR,output='sos'),y);y=signal.sosfilt(signal.butter(2,70,'high',fs=SR,output='sos'),y+.32*lo-.42*hi)
  e=np.sqrt(signal.lfilter([.004],[1,-.996],y**2)+1e-9);y=y*np.clip(.085/e,.75,1.3)**.45;v=np.sqrt(np.mean(y[np.abs(y)>.01]**2)) if (np.abs(y)>.01).any() else 1;y=y*(.078/v)
  if tail: y=np.concatenate([y,np.zeros(int(SR*.9))])
  y=y+.10*signal.fftconvolve(y,ir)[:len(y)]*1.0
  y[-2400:]*=np.linspace(1,0,2400);p=np.abs(y).max();return (y*(.7/p) if p>.7 else y).astype(np.float32)
def make(s,sp):
  y=np.array(T.generate(s,sid=BLEND[who],speed=sp/PS).samples,np.float32);return y if PS==1 else signal.resample_poly(y,FR.denominator,FR.numerator).astype(np.float32)
def voice(text,sp):
  out=[]
  for s in re.split(r'(?<=[.!?])\s+',text): out+=[trim(make(s,sp)),np.zeros(int(SR*(.55 if what=='nidra' else .35)),np.float32)]
  return np.concatenate(out[:-1])
def best(text,spoken,sp):
  b=None
  short=len(spoken.split())<4;tries=[(x,v) for v in (sp,sp*.93,sp*1.07) for x in ([spoken.rstrip('.'),spoken,spoken.rstrip('.')+','] if short else [spoken])]+([] if short else [(spoken,sp*.88),(spoken,sp*1.12)])
  if len(spoken.split())==1: tries+=[(f'{w} {spoken.lower()}',v) for v in(sp,sp*1.08) for w in('The','Your')]   # some single words are clearer with an article
  for x,v in tries:
    y=voice(x,v)
    if not short and .045<len(y)/SR/len(text)<.13: return 1,y,''   # long lines are safe; only their length is checked
    h=hear(y);k=score(x if x.split()[0] in('The','Your') else text,h)
    if b is None or k>b[0]+.02:b=(k,y,h)
    if k>.95:break
  return b
if what=='nidra':
  D='/home/claude/hatha-yogashale/nidra/'+who+'/';L=list(dict.fromkeys(t for m in(15,30,45,60) for s in script.session(m) for t,_ in s['lines'] if t[0]!='@'));name=lambda t:hashlib.sha1(t.encode()).hexdigest()[:12];jobs=[(name(t),t,script.speech(t)) for t in L]
  enc=['-ar','24000','-ac','1','-c:a','libmp3lame','-b:a','48k','-reservoir','0','-write_xing','0','-id3v2_version','0','-map_metadata','-1']
else:
  D=f'/home/claude/hatha-yogashale/public/voice/{who if who[1:].isdigit() else "calm-"+who}/';J=json.load(open('/tmp/lines.json'));fix=lambda x:re.sub(r'\b\d+\b',lambda m:W[m[0]],x.replace('2.46','two, forty six').replace('–',' ').replace('’',"'").replace("Child's",'Childs').replace('Marīci','mareechi').replace('Mudrā','mudra').replace(' II',' two').replace('2.46','two, forty six'));jobs=[(k,t,fix(t)) for k,t in J.items()];enc=['-ar','24000','-ac','1','-c:a','libmp3lame','-b:a','40k']
os.makedirs(D,exist_ok=True);low=[]
if os.environ.get('REV'): jobs=jobs[::-1]   # two recorders can meet in the middle
for k,t,sp in jobs:
  f=D+k+'.mp3'
  if os.path.exists(f): continue
  q,y,h=best(sp.replace('mareechi','marichi') if what=='coach' else t,sp,.76 if what=='nidra' else .82);y=warm(y,what=='nidra')
  if what=='nidra':y=np.concatenate([y,np.zeros(-len(y)%576,np.float32)])
  subprocess.run(['ffmpeg','-loglevel','error','-y','-f','f32le','-ar','24000','-ac','1','-i','-',*enc,f],input=y.astype(np.float32).tobytes(),check=True)
  if q<.9: low.append((round(q,2),t,h));print('  ?',round(q,2),t,'=>',h,flush=True)
if what=='coach': json.dump([k for k,_,_ in jobs],open(D+'index.json','w'))
print('done',who,what,len(jobs),'unclear',len(low))
