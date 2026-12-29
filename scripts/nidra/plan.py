"""Fits each script to its exact length by stretching or shortening the silences, for each voice, and writes the files the website needs."""
import json,os,hashlib,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import script
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../');F=576/24000;BYTES=144;name=lambda t:'bell' if t=='@bell' else hashlib.sha1(t.encode()).hexdigest()[:12]
VOICES=[v for v in('female','male','f20','m20','f30','m30','f50','m50') if os.path.isdir(f'{R}nidra/{v}') and all(os.path.exists(f'{R}nidra/{v}/{name(t)}.mp3') for M in(15,30,45,60) for s in script.session(M) for t,_ in s['lines'] if t[0]!='@')]
page={'voices':VOICES,'sessions':{}};plan={}
for M in(15,30,45,60):
  S=script.session(M);page['sessions'][M]={'stages':[{'id':s['id'],'title':s['title'],'text':[t for t,_ in s['lines'] if t[0]!='@']} for s in S]}
  for v in VOICES:
    fr=lambda t:os.path.getsize(f'{R}nidra/{v}/{name(t)}.mp3')//BYTES if t!='@bell' else os.path.getsize(f'{R}nidra/bell.mp3')//BYTES
    lines=[(t,q) for s in S for t,q in s['lines']];tail=lambda t:0 if t[0]=='@' else .9   # each recording already ends with .9 s of fading room sound
    speech=sum(fr(t) for t,_ in lines);want=round(M*60/F)-speech;own=sum(q for _,q in lines);k=(want*F+sum(tail(t) for t,_ in lines))/own
    out=[];sil=[max(0,round((q*k-tail(t))/F)) for t,q in lines];sil[-1]+=want-sum(sil);at=[];n=0;i=0
    for s in S:
      at.append(round(n*F,1))
      for t,_ in s['lines']: out.append([name(t),sil[i]]);n+=fr(t)+sil[i];i+=1
    plan[f'{M}-{v}']=out;page['sessions'][M][v]=at;print(M,v,'silence x',round(k,2),'total',round(n*F/60,3),'speech share',round(speech*F/60/M,2))
json.dump(plan,open(R+'nidra/plan.json','w'),separators=(',',':'));json.dump(page,open(R+'src/data/nidra.json','w'),ensure_ascii=False,indent=1)
