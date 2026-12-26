"""Raskere åpning på Draugen: draugen i første bilde, ingen stille tittel. Klipper lyden fra ferdig miks (draugen-hd.mp4)."""
import subprocess,re,os
from PIL import Image,ImageDraw,ImageFont
B='/mnt/project-files/youtube/draugen/'; W='/tmp/dr2/'; V=W+'v.mp4'; F=30; XF=0.2
# (start i original, lengde, volum)
SEG=[(22.9,2.6,2.6),(10.5,4.3,1),(15.85,6.15,1),(22.9,2.2,2.6),(29.4,5.9,1),(35.85,7.9,1)]
RES=46.5; VID=47.4                      # lyd / bilde fra originalen
def run(a): 
    r=subprocess.run(a,capture_output=True,text=True)
    if r.returncode: raise SystemExit(r.stderr[-900:])
# (bilde, utsnitt x0,y0,x1,y1 i andeler, lengde, zoom fra, zoom til, tittel)
P=[('04',(.18,.05,.86,.73),2.6,1.0,1.16,0),('02',(0,0,1,1),4.3,1.0,1.1,0),('03',(0,0,1,1),3.0,1.0,1.08,0),
   ('28',(0,0,1,1),3.15,1.0,1.14,0),('03',(0,0,.55,.55),2.2,1.0,1.08,0),('04',(0,0,1,1),5.9,1.0,1.22,0),
   ('15',(.42,0,1,.58),7.9+VID-RES,1.0,1.12,1)]
LS='/usr/share/fonts/truetype/liberation/'
D=0.4 # overtoning mellom bildene
for i,(n,c,L,z0,z1,t) in enumerate(P):
    im=Image.open(f'{B}bilder/dr-{n}.png').convert('RGB'); w,h=im.size
    im=im.crop((int(c[0]*w),int(c[1]*h),int(c[2]*w),int(c[3]*h))); w,h=im.size
    k=max(1920/w,1080/h)*1.5; im=im.resize((int(w*k)+1,int(h*k)+1),Image.LANCZOS); w,h=im.size
    im=im.crop(((w-2880)//2,(h-1620)//2,(w-2880)//2+2880,(h-1620)//2+1620)); im.save(f'{W}p{i}.png')
    d=L+D/2+(D/2 if i else 0); fr=int(d*F)+2
    if not os.path.exists(f'{W}c{i}.mp4'): run(['ffmpeg','-y','-v','error','-framerate',str(F),'-loop','1','-t',f'{d:.3f}','-i',f'{W}p{i}.png','-vf',
      f"scale=3840:2160,zoompan=z='{z0}+({z1}-{z0})*on/{fr}':x='(iw-iw/zoom)*.5':y='(ih-ih/zoom)*.45':d=1:s=1920x1080:fps={F},trim=duration={d:.3f},setsar=1,format=yuv420p",
      '-c:v','libx264','-preset','veryfast','-crf','14',f'{W}c{i}.mp4'])
t=Image.new('RGBA',(1920,1080)); g=ImageDraw.Draw(t)
for s,f,y in(('The Draugen','LiberationSerif-Bold.ttf',860),('Fjords & Folklore','LiberationSerif-Italic.ttf',965)):
    ft=ImageFont.truetype(LS+f,100 if 'The' in s else 46); x=(1920-g.textlength(s,font=ft))/2
    g.text((x+3,y+3),s,font=ft,fill=(0,0,0,220)); g.text((x,y),s,font=ft,fill=(250,244,230,255))
t.save(W+'t.png')
INTRO=sum(p[2] for p in P); SHIFT=VID-INTRO
inp=[];fc=[];prev='0:v';o=0
for i in range(len(P)): inp+=['-i',f'{W}c{i}.mp4']
for i in range(1,len(P)):
    o+=P[i-1][2]; fc.append(f'[{prev}][{i}:v]xfade=transition=fade:duration={D}:offset={o-D/2:.3f}[x{i}]'); prev=f'x{i}'
n=len(P); inp+=['-loop','1','-framerate',str(F),'-t',f'{P[-1][2]:.2f}','-i',W+'t.png']; t0=o+0.6
fc.append(f"[{n}:v]format=rgba,fade=t=in:st=0:d=0.5:alpha=1,fade=t=out:st=5.2:d=0.7:alpha=1,setpts=PTS+{t0:.3f}/TB[tt]")
fc.append(f"[{prev}][tt]overlay=eof_action=pass,fps={F},format=yuv420p[iv]")
X264=['-c:v','libx264','-profile:v','high','-level','4.1','-r',str(F)]
run(['ffmpeg','-y','-v','error',*inp,'-filter_complex',';'.join(fc),'-map','[iv]',*X264,'-preset','veryfast','-crf','14',W+'intro.mp4'])
# lyd
S=SEG+[(RES,None,1)]; fa=[]; ia=[]
for i,(a,L,g_) in enumerate(S):
    ia+=['-ss',f'{a}']+(['-t',f'{L+XF:.3f}'] if L else [])+['-i',W+'orig.wav']
    fa.append(f"[{i}:a]volume={g_}"+(",afade=t=in:d=0.05" if i==0 else '')+f"[a{i}]")
p='a0'
for i in range(1,len(S)): fa.append(f'[{p}][a{i}]acrossfade=d={XF}:c1=tri:c2=tri[y{i}]'); p=f'y{i}'
fa.append(f'[{p}]alimiter=limit=0.95[a]')
run(['ffmpeg','-y','-v','error','-i',V,'-vn',W+'orig.wav'])
run(['ffmpeg','-y','-v','error',*ia,'-filter_complex',';'.join(fa),'-map','[a]',W+'lyd.wav'])
run(['ffmpeg','-y','-v','error','-i',W+'intro.mp4','-ss',f'{VID-D/2}','-i',V,'-i',W+'lyd.wav','-filter_complex',
  f"[0:v]settb=1/15360,fps={F}[i];[1:v]settb=1/15360,fps={F}[r];[i][r]xfade=transition=fade:duration={D}:offset={INTRO-D/2:.3f},format=yuv420p[v]",
  '-map','[v]','-map','2:a',*os.environ.get('LIM','').split(),*X264,'-preset','veryfast','-crf','18','-c:a','aac','-b:a','160k','-movflags','+faststart',W+'ny.mp4'])
# undertekster
def ts(s): h,m,x=s.replace(',','.').split(':'); return int(h)*3600+int(m)*60+float(x)
def ft(x): ms=round(x*1000); return f'{ms//3600000:02d}:{ms//60000%60:02d}:{ms//1000%60:02d},{ms%1000:03d}'
cues=[]
for b in open(B+'draugen-en.srt').read().strip().split('\n\n'):
    l=b.split('\n'); a,e=map(ts,l[1].split(' --> ')); cues.append((a,e,'\n'.join(l[2:])))
out=[];o=0
for a,L,g_ in SEG:
    if g_==1: out+=[(o+s-a,o+e-a,x) for s,e,x in cues if a-.1<=s<a+L]
    o+=L
out+=[(s-SHIFT,e-SHIFT,x) for s,e,x in cues if s>=RES]
open(W+'ny.srt','w').write('\n\n'.join(f'{i+1}\n{ft(a)} --> {ft(e)}\n{x}' for i,(a,e,x) in enumerate(out))+'\n')
print('INTRO',INTRO,'SHIFT',SHIFT)
