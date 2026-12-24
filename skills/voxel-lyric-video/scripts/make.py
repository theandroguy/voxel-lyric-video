"""Voxel lyric video maker.
  setup | new <song> <audio> | align <song> | glyphs <song> | stills <song> [scene..] | preview <song> [scene..] | render <song> [scene..] | encode <song> | demo
Songs live in ./songs/<song> of the folder you run it from."""
import sys,os,re,json,shutil,subprocess as sp,glob
from concurrent.futures import ThreadPoolExecutor
for _s in (sys.stdout,sys.stderr): _s.reconfigure(encoding="utf-8",errors="replace")   # Hindi in messages
H=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(H); WIN=os.name=='nt'; VENV=os.path.expanduser('~/.voxel-lyric-video/venv'); PY=VENV+('/Scripts/python.exe' if WIN else '/bin/python')
def find(*c):
    for p in c:
        g=sorted(glob.glob(p)); 
        if g: return g[-1]
    sys.exit('Not found. Install it, or set the BLENDER / CHROME environment variable to its full path. Looked in: '+', '.join(c))
BLENDER=lambda: os.environ.get('BLENDER') or shutil.which('blender') or find('C:/Program Files/Blender Foundation/Blender */blender.exe','/Applications/Blender.app/Contents/MacOS/Blender')
CHROME=lambda: os.environ.get('CHROME') or shutil.which('google-chrome') or shutil.which('chromium') or find('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome','C:/Program Files/Google/Chrome/Application/chrome.exe','C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe')
def run(*a,**k): sp.run([str(x) for x in a],check=True,**k)
def lyrics(P):
    L=[l.strip().split('|') for l in open(P+'/lyrics.txt',encoding='utf-8-sig') if l.strip()]
    for n,l in enumerate(L,1):
        if len(l)!=2 or len(l[0].split())!=len(l[1].split()): sys.exit(f'lyrics.txt line {n}: need "roman words | hindi words" with the same number of words: {l}')
        if re.search(r"[^a-z' ]",l[0].strip().lower()): sys.exit(f'lyrics.txt line {n}: roman side may only use a-z')
    return L
def setup():
    run(sys.executable,'-m','venv',VENV); run(PY,'-m','pip','install','-q','torch','torchaudio','soundfile','demucs','librosa'); run(sys.executable,'-m','pip','install','-q','pillow','numpy')
def new(P,mp3):
    if os.path.exists(P): sys.exit(P+' already exists')
    os.makedirs(P); run('ffmpeg','-v','error','-y','-i',mp3,'-vn','-c:a','libmp3lame','-q:a',0,P+'/song.mp3'); shutil.copy(ROOT+'/template/shots.py',P); shutil.copy(ROOT+'/template/lyrics.txt',P); print('Now write',P+'/lyrics.txt')
def wav(P):
    if os.path.exists(P+'/song.wav'): return
    if os.path.exists(P+'/song.mp3'): run('ffmpeg','-v','error','-y','-i',P+'/song.mp3','-ac',2,'-ar',44100,P+'/song.wav')
    else: run('ffmpeg','-v','error','-y','-f','lavfi','-i','anullsrc=r=44100:cl=stereo','-t',end(P)-2,P+'/song.wav')   # the demo has no song
def demo():
    P=os.getcwd()+'/songs/demo'
    if os.path.exists(P): sys.exit(P+' already exists')
    shutil.copytree(ROOT+'/examples/demo',P); print('Copied to',P,'- now: glyphs demo, stills demo, preview demo')
def align(P):
    lyrics(P); wav(P); run(PY,H+'/align.py',P)
def glyphs(P):
    from PIL import Image; import numpy as np
    ws=list(dict.fromkeys(w for l in lyrics(P) for w in l[1].split())); T=P+'/tmp'; os.makedirs(T,exist_ok=True)
    open(T+'/w.html','w',encoding='utf8').write('<meta charset=utf8><link href="https://fonts.googleapis.com/css2?family=Mukta:wght@800&display=block" rel=stylesheet><style>body{margin:0;background:#000;color:#fff;font:800 80px/140px Mukta,"Nirmala UI";white-space:nowrap}div{height:140px;padding-left:20px}</style>'+''.join(f'<div>{w}</div>' for w in ws))
    if os.path.exists(T+'/w.png'): os.remove(T+'/w.png')
    run(CHROME(),'--headless=new','--user-data-dir='+T+'/chrome',f'--window-size=700,{len(ws)*140}','--virtual-time-budget=8000','--screenshot='+T+'/w.png','file:///'+T.lstrip('/')+'/w.html',stderr=sp.DEVNULL)
    im=np.array(Image.open(T+'/w.png').convert('L'))/255.; out={}
    for k,w in enumerate(ws):
        c=im[k*140:k*140+138,:699].reshape(46,3,233,3).mean((1,3))>.45; ys,xs=np.where(c); out[w]=[[int(x-xs.min()),int(ys.max()-y)] for y,x in zip(ys,xs)]
    json.dump(out,open(P+'/glyphs.json','w')); print(len(ws),'words ok; look at',T+'/w.png')
def blender(P,out,mode,pct,samples,ks):
    os.makedirs(out,exist_ok=True); os.makedirs(P+'/logs',exist_ok=True)
    def one(k):
        lg=f'{P}/logs/{mode}_{k}.log'
        with open(lg,'w') as f: sp.run([BLENDER(),'-b','--factory-startup','-P',H+'/render.py','--',str(k),mode,str(pct),str(samples),out],stdout=f,stderr=f,env={**os.environ,'PROJ':P})
        t=open(lg,errors='ignore').read(); bad='Traceback' in t; print('scene',k,'FAILED, see '+lg if bad else 'ok',flush=True); return bad
    with ThreadPoolExecutor(2) as ex: bad=list(ex.map(one,ks))   # 2 at once fits a 6 GB GPU
    if any(bad): sys.exit(1)
def scenes(P,a): return [int(x) for x in a] or range(max(o['line'] for o in json.load(open(P+'/words.json')))+1)
def stills(P,*a):
    ks=scenes(P,a); T=P+'/stills'; blender(P,T,'still',35,8,ks); run(sys.executable,H+'/sheet.py',P+'/stills.jpg',*[f'{T}/{k:02d}_{i}.jpg' for k in ks for i in range(3)]); print('look at',P+'/stills.jpg')
def frames(P,d,a,pct,s):
    if a or d=='preview':   # named scenes are redone; otherwise a stopped render resumes
        t=[round(x*30) for x in cuts(P)]
        for k in scenes(P,a):
            for f in range(t[k],t[k+1]):
                if os.path.exists(f'{P}/{d}/{f:04d}.jpg'): os.remove(f'{P}/{d}/{f:04d}.jpg')
    blender(P,P+'/'+d,'anim',pct,s,scenes(P,a))
def end(P): return float(re.search(r'^END=([\d.]+)',open(P+'/shots.py',encoding='utf8').read(),re.M)[1])
def cuts(P):
    J=json.load(open(P+'/words.json')); return [0]+[next(o['s'] for o in J if o['line']==i)-.35 for i in range(1,J[-1]['line']+1)]+[end(P)]
def encode(P,d='frames'):
    E=end(P); n=round(E*30); have=len(glob.glob(f'{P}/{d}/*.jpg')); name=os.path.basename(P)
    if have<n: sys.exit(f'only {have} of {n} frames in {d}: run render again, it continues where it stopped')
    wav(P); s=float(sp.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',P+'/song.wav']))
    # song untouched; only its last 0.6 s feeds a soft echo that covers the extra picture at the end
    af=(f'[1:a]asplit[x][y];[x]afade=t=out:st={s-.15}:d=0.14,apad=whole_dur={E}[dry];[y]atrim={s-.64}:{s-.01},asetpts=PTS-STARTPTS,afade=t=in:d=0.3,apad=pad_dur=2.2,aecho=1:1:170|360|640|980:0.4|0.28|0.18|0.1,volume=0.5,adelay={int((s-.48)*1000)}:all=1[wet];'
        f'[dry][wet]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.98:level=0,atrim=0:{E},afade=t=out:st={E-.9}:d=0.9[a];[0:v]crop=trunc(iw/2)*2:trunc(ih/2)*2,scale=in_range=pc:out_range=tv,format=yuv420p,fade=t=out:st={E-.4}:d=0.4[v]')
    o=f'{P}/{name}'+('-preview' if d=='preview' else ''); run('ffmpeg','-v','error','-y','-framerate',30,'-start_number',0,'-i',f'{P}/{d}/%04d.jpg','-i',P+'/song.wav','-filter_complex',af,'-map','[v]','-map','[a]','-c:v','libx264','-preset','medium','-crf',18,'-c:a','aac','-b:a','256k','-movflags','+faststart','-t',E,o+'.mp4'); print(o+'.mp4')
    if d=='frames': run('ffmpeg','-v','error','-y','-i',o+'.mp4','-vf','scale=720:-2','-c:v','libx264','-b:v','2000k','-maxrate','3500k','-bufsize','6M','-c:a','aac','-b:a','128k','-movflags','+faststart',o+'-whatsapp.mp4'); print(o+'-whatsapp.mp4')
if __name__=='__main__':
    c,*a=sys.argv[1:] or [''] ; cmds=dict(new=new,align=align,glyphs=glyphs,stills=stills,encode=encode,preview=lambda P,*a:(frames(P,'preview',a,33,6),encode(P,'preview')),render=lambda P,*a:(frames(P,'frames',a,100,20),encode(P)))
    if c in('setup','demo'): globals()[c]()
    elif c in cmds and a: cmds[c]((os.getcwd()+'/songs/'+a[0]).replace('\\','/'),*a[1:])
    else: print(__doc__)
