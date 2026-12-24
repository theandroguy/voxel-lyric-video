"""Vocals split + forced alignment (runs in .venv, make.py calls it): lyrics.txt + song.wav -> words.json"""
import sys,json,subprocess,os,torch,torchaudio,librosa,numpy as np
P=sys.argv[1]; os.chdir(P)
if not os.path.exists('sep/htdemucs/song/vocals.wav'): subprocess.run([sys.executable,'-m','demucs','--two-stems','vocals','-n','htdemucs','-o','sep','song.wav'],check=True)
y,_=librosa.load('sep/htdemucs/song/vocals.wav',sr=16000)
L=[l.split('|')[0].lower().split() for l in open('lyrics.txt',encoding='utf-8-sig') if l.strip()]; W=[(i,w) for i,l in enumerate(L) for w in l]
b=torchaudio.pipelines.MMS_FA; m=b.get_model(); tk=b.get_tokenizer(); al=b.get_aligner()
with torch.inference_mode(): em,_=m(torch.tensor(y)[None])
sp=al(em[0],tk([w for _,w in W])); r=len(y)/em.shape[1]/16000
out=[dict(line=i,w=w,s=round(s[0].start*r,2),e=round(s[-1].end*r,2),p=round(float(np.mean([x.score for x in s])),2)) for (i,w),s in zip(W,sp)]
json.dump(out,open('words.json','w'),indent=0)
for o in out: print(o['line'],o['w'],o['s'],o['e'],'  <- low confidence, check by ear' if o['p']<.15 else '')
