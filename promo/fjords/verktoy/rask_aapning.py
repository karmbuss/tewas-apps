"""Rask åpning på sagnfilmene: monsteret i første bilde, tittelen over «Welcome …». Klipper lyden fra ferdig miks (<film>-hd.mp4).
Bruk: python3 rask_aapning.py <film> [test]   (lyd = bytt bare lyden i en ferdig film; test = bare de første 40 s; åpningsbildene gjenbrukes når oppsettet er uendret)  -> /tmp/ap/<film>/ny.mp4, ny.srt, beskrivelse.txt"""
import subprocess,re,os,sys,glob
from PIL import Image,ImageDraw,ImageFont
from concurrent.futures import ThreadPoolExecutor
A=(0,0,1,1)
# seg: (lyd fra, lyd til, volum, [(bilde, utsnitt x0,y0,x1,y1, andel av tiden, zoom)], tittel?)
C={
'oskoreia':dict(p='ok',t='Åsgårdsreien',res=47.7,vid=48.55,seg=[
 (17.6,20.4,1.6,[('06',(.12,0,.9,.78),1,.14)],0),(2.95,5.58,1,[('01',A,1,.06)],0),
 (9.7,16.9,1,[('02',A,3,.06),('05',A,4.2,.14)],0),(25.35,30.9,1,[('03',A,1,.08)],0),
 (31.65,37.5,1,[('22',A,2.6,.08),('04',A,3.2,.14)],0),(38.5,44.7,1,[('29',(.05,0,.95,.9),1,.1)],1)]),
'nordlys':dict(p='nl',t='The Northern Lights',res=40.0,vid=40.85,seg=[
 (54.03,57.25,1,[('06',A,1,.12)],0),(2.95,6.1,1,[('01',A,1,.08)],0),(11.1,14.2,1,[('23',A,1,.14)],0),
 (15.3,21.7,1,[('21',A,3.3,.1),('03',A,3.1,.1)],0),(22.7,29.3,1,[('27',A,1.5,.06),('04',A,5.1,.12)],0),
 (30.45,37.0,1,[('10',A,1,.1)],1)]),
'kraken':dict(p='kr',t='The Kraken',res=54.0,vid=54.9,seg=[
 (36.0,38.6,1.6,[('05b',A,1,.16)],0),(9.1,12.15,1,[('01',(.05,.2,.8,.95),1,.08)],0),
 (13.05,18.45,1,[('02',A,1,.12)],0),(19.1,22.75,1,[('03',A,1,.08)],0),
 (26.35,34.0,1,[('02',(.3,.1,1,.8),3.4,.08),('04',A,4.25,.14)],0),(36.0,38.2,1.6,[('14',A,1,.1)],0),
 (42.7,51.1,1,[('09',A,4.3,.1),('25',A,4.1,.08)],1)]),
'nokken':dict(p='nk',t='The Nøkken',res=46.9,vid=47.75,seg=[
 (32.1,36.8,1,[('13',(.1,0,1,.9),2.2,.08),('10',A,2.5,.12)],0),(2.95,5.6,1,[('01',A,1,.06)],0),
 (10.35,15.7,1,[('02',A,2.6,.08),('27',A,2.75,.1)],0),(16.4,23.2,1,[('03',A,1,.2)],0),
 (24.0,27.5,1.3,[('08',A,1,.1)],0),(37.6,44.0,1,[('10',(.2,.05,1,.85),1,.1)],1)]),
'troll':dict(p='tr',t='The Trolls',res=38.6,vid=39.45,seg=[
 (13.8,16.4,1.5,[('02',(.05,0,.85,.8),1,.12)],0),(7.05,13.4,1,[('01',A,2.4,.06),('33',A,3.95,.12)],0),
 (19.7,23.6,1,[('03',A,1,.12)],0),(24.35,28.95,1,[('04',A,3.1,.1),('05',A,1.5,.05)],0),
 (29.5,35.7,1,[('17',A,3,.08),('13',A,3.2,.1)],1)]),
'mara':dict(p='ma',t='The Mara',res=42.35,vid=43.2,seg=[
 (21.5,23.9,1.5,[('04',(.12,0,.9,.78),1,.12)],0),(2.95,6.15,1,[('01',A,1,.06)],0),
 (9.4,14.2,1,[('03',A,1,.12)],0),(15.2,20.7,1,[('04',A,2,.06),('19',A,3.5,.1)],0),
 (27.6,31.0,1,[('06',A,1,.1)],0),(31.9,39.3,1,[('26',A,3.6,.08),('31',A,3.8,.1)],1)]),
}
f=sys.argv[1]; c=C[f]; test='test' in sys.argv
B=f'/mnt/project-files/youtube/{f}/'; W=f'/tmp/ap/{f}/'; os.makedirs(W,exist_ok=True); V=W+'v.mp4'; F=30; XF=0.2; D=0.4
if not os.path.exists(V): subprocess.run(['cp',glob.glob(B+'*-hd.mp4')[0],V],check=True)
K=W+'cfg.txt'; gjenbruk=os.path.exists(K) and open(K).read()==repr(c) and os.path.exists(W+'intro.mp4')
def run(a):
    r=subprocess.run(a,capture_output=True,text=True)
    if r.returncode: raise SystemExit(' '.join(a)[:200]+r.stderr[-900:])
RES,VID=c['res'],c['vid']; SEG=[(a,b-a,g) for a,b,g,_,_ in c['seg']]
P=[];t0=None
for a,b,g,im,ti in c['seg']:
    s=sum(i[2] for i in im)
    if ti: t0=sum(p[2] for p in P)+0.6; tl=b-a
    for n,u,w,z in im: P.append([n,u,(b-a)*w/s,z])
P[-1][2]+=VID-RES
INTRO=sum(p[2] for p in P); SHIFT=VID-INTRO
def clip(i):
    n,u,L,z=P[i]; im=Image.open(f'{B}bilder/{c["p"]}-{n}.png').convert('RGB'); w,h=im.size
    im=im.crop((int(u[0]*w),int(u[1]*h),int(u[2]*w),int(u[3]*h))); w,h=im.size
    k=max(2880/w,1620/h); im=im.resize((round(w*k)+1,round(h*k)+1),Image.LANCZOS); w,h=im.size
    im=im.crop(((w-2880)//2,(h-1620)//2,(w-2880)//2+2880,(h-1620)//2+1620)); im.save(f'{W}p{i}.png')
    d=L+D/2+(D/2 if i else 0); fr=int(d*F)+2
    run(['ffmpeg','-y','-v','error','-framerate',str(F),'-loop','1','-t',f'{d:.3f}','-i',f'{W}p{i}.png','-vf',
      f"scale=3840:2160,zoompan=z='1+{z}*on/{fr}':x='(iw-iw/zoom)*.5':y='(ih-ih/zoom)*.45':d=1:s=1920x1080:fps={F},trim=duration={d:.3f},setsar=1,format=yuv420p",
      '-c:v','libx264','-preset','veryfast','-crf','14','-threads','1',f'{W}c{i}.mp4'])
if not gjenbruk:
  with ThreadPoolExecutor(4) as e: list(e.map(clip,range(len(P))))
t=Image.new('RGBA',(1920,1080)); g=ImageDraw.Draw(t); LS='/usr/share/fonts/truetype/liberation/LiberationSerif-'
for s,fn,z,y in((c['t'],'Bold',100,860),('Fjords & Folklore','Italic',46,970)):
    ft=ImageFont.truetype(LS+fn+'.ttf',z); x=(1920-g.textlength(s,font=ft))/2
    g.text((x+3,y+3),s,font=ft,fill=(0,0,0,220),stroke_width=2,stroke_fill=(0,0,0,120)); g.text((x,y),s,font=ft,fill=(250,244,230,255))
t.save(W+'t.png')
inp=[];fc=[];prev='0:v';o=0;n=len(P)
for i in range(n): inp+=['-i',f'{W}c{i}.mp4']
for i in range(1,n):
    o+=P[i-1][2]; fc.append(f'[{prev}][{i}:v]xfade=transition=fade:duration={D}:offset={o-D/2:.3f}[x{i}]'); prev=f'x{i}'
inp+=['-loop','1','-framerate',str(F),'-t',f'{tl:.2f}','-i',W+'t.png']
fc.append(f"[{n}:v]format=rgba,fade=t=in:st=0:d=0.5:alpha=1,fade=t=out:st={min(5,tl-1.4):.2f}:d=0.6:alpha=1,setpts=PTS+{t0:.3f}/TB[tt]")
fc.append(f"[{prev}][tt]overlay=eof_action=pass,fps={F},format=yuv420p[iv]")
X=['-c:v','libx264','-profile:v','high','-level','4.1','-r',str(F)]
if not gjenbruk: run(['ffmpeg','-y','-v','error',*inp,'-filter_complex',';'.join(fc),'-map','[iv]',*X,'-preset','veryfast','-crf','14',W+'intro.mp4'])
open(K,'w').write(repr(c))
run(['ffmpeg','-y','-v','error','-i',V,'-vn',W+'orig.wav'])
S=SEG+[(RES,None,1)]; fa=[]; ia=[]
for i,(a,L,v) in enumerate(S):
    # overgangen ligger midt på klippet, så det første ordet i hver replikk får full styrke
    ia+=['-ss',f'{a-(XF/2 if i else 0):.3f}']+(['-t',f'{L+(XF if i else XF/2):.3f}'] if L else [])+['-i',W+'orig.wav']
    fa.append(f"[{i}:a]volume={v}"+(",afade=t=in:d=0.05" if i==0 else '')+f"[a{i}]")
q='a0'
for i in range(1,len(S)): fa.append(f'[{q}][a{i}]acrossfade=d={XF}:c1=tri:c2=tri[y{i}]'); q=f'y{i}'
fa.append(f'[{q}]alimiter=limit=0.95[a]')
run(['ffmpeg','-y','-v','error',*ia,'-filter_complex',';'.join(fa),'-map','[a]',W+'lyd.wav'])
if 'lyd' in sys.argv:  # bytt bare lyden i ny.mp4
    run(['ffmpeg','-y','-v','error','-i',W+'ny.mp4','-i',W+'lyd.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','160k','-movflags','+faststart',W+'ny2.mp4']); os.replace(W+'ny2.mp4',W+'ny.mp4')
else: run(['ffmpeg','-y','-v','error','-i',W+'intro.mp4','-ss',f'{VID-D/2}','-i',V,'-i',W+'lyd.wav','-filter_complex',
  f"[0:v]settb=1/15360,fps={F}[i];[1:v]settb=1/15360,fps={F}[r];[i][r]xfade=transition=fade:duration={D}:offset={INTRO-D/2:.3f},format=yuv420p[v]",
  '-map','[v]','-map','2:a',*(['-t','40'] if test else []),*X,'-preset','veryfast','-crf','18','-c:a','aac','-b:a','160k','-movflags','+faststart',W+('test.mp4' if test else 'ny.mp4')])
def ts(s): h,m,x=s.replace(',','.').split(':'); return int(h)*3600+int(m)*60+float(x)
def ft(x): ms=round(x*1000); return f'{ms//3600000:02d}:{ms//60000%60:02d}:{ms//1000%60:02d},{ms%1000:03d}'
cues=[]
for b in open(glob.glob(B+'*-en.srt')[0]).read().strip().split('\n\n'):
    l=b.split('\n'); a,e=map(ts,l[1].split(' --> ')); cues.append((a,e,'\n'.join(l[2:])))
out=[];o=0
for a,L,_ in SEG:
    out+=[(o+s-a,min(o+e-a,o+L),x) for s,e,x in cues if a-.1<=s<a+L-.3]; o+=L
out+=[(s-SHIFT,e-SHIFT,x) for s,e,x in cues if s>=RES]
open(W+'ny.srt','w').write('\n\n'.join(f'{i+1}\n{ft(a)} --> {ft(e)}\n{x}' for i,(a,e,x) in enumerate(out))+'\n')
s=open(B+'beskrivelse.txt').read()
def kap(m): k=int(m[1])*60+int(m[2]); k=0 if k==0 else round(k-SHIFT); return f'{k//60}:{k%60:02d} '
open(W+'beskrivelse.txt','w').write(re.sub(r'(?m)^(\d):(\d\d) ',kap,s))
print(f,'åpning',round(INTRO,2),'kortere',round(SHIFT,2),'s'); print(' / '.join(f'{a:.1f} {x}'.replace('\n',' ') for a,e,x in out[:14]))
