# Calm voices: Kokoro voice styles blended towards a soft, breathy delivery, spoken slowly, then warmed.
import sherpa_onnx,numpy as np,os,re,subprocess,shutil
D='/home/claude/tts/kokoro-multi-lang-v1_0/';N=510*256;ID=dict(bella=2,heart=3,nicole=6,sarah=9,michael=16,onyx=17,echo=12,santa=19,emma=21,isabella=22,lily=23,daniel=24,fable=25,george=26,lewis=27)
BLEND={}
def blends(B):
  global STY;STY=D+f'voices-{os.getpid()}.bin'
  v=np.fromfile(D+'voices.bin',np.float32).reshape(-1,N);out=v.copy()
  for i,(n,w) in enumerate(B.items()): out[i]=sum(v[ID[k]]*x for k,x in w.items())/sum(w.values());BLEND[n]=i
  out.tofile(STY)
def tts(acc):
  k=sherpa_onnx.OfflineTtsKokoroModelConfig(model=D+'model.onnx',voices=STY,tokens=D+'tokens.txt',data_dir=D+'espeak-ng-data',dict_dir=D+'dict',lexicon=D+f'lexicon-{acc}-en.txt')
  return sherpa_onnx.OfflineTts(sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(kokoro=k,num_threads=int(os.environ.get('TH','2'))),max_num_sentences=1))
