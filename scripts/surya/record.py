"""Records the twelve mantras (exact sounds, Hindi voices of Kokoro, Apache 2.0) and the spoken guidance of the Sun Salutation.
usage: record.py female|male    needs the same tools as scripts/nidra/record.py"""
import sys,os,json,subprocess;sys.path[:0]=["/home/claude/hatha-yogashale/scripts/nidra"]
import calm;who=sys.argv[1];sys.argv=['x','coach',who];src=open('/home/claude/hatha-yogashale/scripts/nidra/record.py').read().split("if what=='nidra':\n  D=")[0];exec(src)
OUT='/home/claude/hatha-yogashale/public/surya/voice/'+who+'/';os.makedirs(OUT,exist_ok=True)
def save(name,y,rate='56k'): subprocess.run(['ffmpeg','-loglevel','error','-y','-f','f32le','-ar','24000','-ac','1','-i','-','-ar','24000','-ac','1','-c:a','libmp3lame','-b:a',rate,'-map_metadata','-1',OUT+name+'.mp3'],input=np.asarray(y,np.float32).tobytes(),check=True)
C=json.load(open('/home/claude/hatha-yogashale/src/data/surya-lines.json'));sec={}
for k,t in C.items():
  sp=.78 if k.startswith(('slow','intro','end')) else .9 if k.startswith('medium') else 1.0
  q,y,h=best(t,t,sp);y=warm(y,False);save(k,y,'48k');sec[k]=round(len(y)/SR,2)
  if q<.9: print('?',round(q,2),t,'=>',h)
# mantras: every word gets its sounds from this table, not from a spelling
P=dict(om='ˈoːm',hram='hɾˈɑːm',hrim='hɾˈiːm',hrum='hɾˈuːm',hraim='hɾˈɛːm',hraum='hɾˈɔːm',hrah='hɾˈəhə',namah='nˈəməhə',mitraya='mɪtɾˈɑːjə',ravaye='ɾˈəʋəjeː',suryaya='suːɾjˈɑːjə',bhanave='bʰˈɑːnəʋeː',khagaya='kʰəɡˈɑːjə',pushne='pˈuːʂɳeː',hiranyagarbhaya='hɪɾəɳjəɡəɾbʰˈɑːjə',marichaye='məɾˈiːʧəjeː',adityaya='ɑːdɪtjˈɑːjə',savitre='səʋˈɪtɾeː',arkaya='əɾkˈɑːjə',bhaskaraya='bʰɑːskəɾˈɑːjə')
lex='/tmp/lex-%s.txt'%who;open(lex,'w').write(open(D+'lexicon-us-en.txt').read().rstrip('\n')+'\n'+''.join(f'qx{k} {" ".join(v)}\n' for k,v in P.items()))
ID.update(alpha=31,beta=32,omega=33,psi=34);blends({'m':dict(omega=.45,psi=.25,onyx=.3) if who=='male' else dict(alpha=.45,beta=.35,nicole=.2)})
k=sherpa_onnx.OfflineTtsKokoroModelConfig(model=D+'model.onnx',voices=calm.STY,tokens=D+'tokens.txt',data_dir=D+'espeak-ng-data',dict_dir=D+'dict',lexicon=lex);TM=sherpa_onnx.OfflineTts(sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(kokoro=k,num_threads=2),max_num_sentences=1))
B='hram hrim hrum hraim hraum hrah'.split()*2;N_='mitraya ravaye suryaya bhanave khagaya pushne hiranyagarbhaya marichaye adityaya savitre arkaya bhaskaraya'.split()
json.dump(sec,open('/tmp/sec-%s.json'%who,'w'))
if all(os.path.exists(OUT+f"mantra-{i+1}.mp3") for i in range(12)): sys.exit()   # the mantras are kept
gen=lambda t:trim(np.array(TM.generate(t,sid=BLEND['m'],speed=.62).samples,np.float32))
for i,(b,n) in enumerate(zip(B,N_)):
  gap=np.zeros(int(SR*.22),np.float32);y=np.concatenate([gen(f'qxom qx{b},'),gap,gen(f'qx{n} qxnamah.')]);y=warm(y,True)[:-int(SR*.25)];y[-3600:]*=np.linspace(1,0,3600);save(f'mantra-{i+1}',y);sec[f'mantra-{i+1}']=round(len(y)/SR,2);print(i+1,n,sec[f'mantra-{i+1}'],hear(y))
json.dump(sec,open('/tmp/sec-%s.json'%who,'w'))
