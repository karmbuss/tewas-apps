import json,subprocess,os,sys
from PIL import Image,ImageOps,ImageFilter,ImageEnhance
ARGS=sys.argv[:]; sys.argv=['x']; exec(open('/tmp/ryps/shorts.py').read().split('# --- word timings')[0])
words=json.load(open(O+'words.json'))
W,H=1080,1920
SH={
 'letters':dict(segs=(6,8),hook="Nobody came in.\nNobody went out."),
 'flowers':dict(segs=(12,14),hook="How do you catch a child\nwho is wild as a bird?"),
 'marks':dict(segs=(15,17),hook="The family with\nfeather marks"),
}
I='/tmp/ryp/img/ry-%s.png'
SHOT={12:[('13',.27,.5),('13',.62,.5)],13:[('25',.42,.5),('14',.62,.5)],14:[('15',.66,1)],6:[('09',.42,.27),('07',.27,.73)],7:[('08',.72,1)],8:[('09',.62,1)],9:[('10',.5,1)],19:[('21',.70,.27),('20',.24,.73)],20:[('21',.62,.5),('22',.42,.5)],21:[('04',.30,.5),('05b',.42,.5)]}
def prep(k,out,fc,w=1380):
    im=ImageOps.exif_transpose(Image.open(I%k)).convert('RGB')
    # scale so height = 1920*1.0 and width >= w
    r=max(w/im.width,H/im.height); im=im.resize((int(im.width*r)+2,int(im.height*r)+2),Image.LANCZOS)
    # limit pan range: crop width to max 1380+?? keep center region
    cw=min(im.width,1420); x=int(min(max(0,fc*im.width-cw/2),im.width-cw)); ch=min(im.height,2200); y=(im.height-ch)//2
    im.crop((x,y,x+cw,y+ch)).save(out,quality=94)
def ts(t):
    h=int(t//3600); m=int(t%3600//60); s=t%60; return f'{h}:{m:02d}:{s:05.2f}'
for name,c in SH.items():
    if len(ARGS)>1 and name not in ARGS[1:]: continue
    a,b=c['segs']
    ws=[w for w in words if a<=w[3]<=b]
    t0=max(0,tl[a][1]-0.25)
    nxt=[w for w in words if w[3]==b+1]
    last=ws[-1][1]
    t1=min(last+2.6, nxt[0][0]-0.15) if nxt else last+2.6
    T=t1-t0
    # clips
    lst=[]
    for i in range(a,b+1):
        s=max(tl[i][1],t0)-t0; e=(tl[i+1][1]-t0 if i<b else T); acc=s
        for j,(k_,fc,fr_) in enumerate(SHOT[i]):
            d=(e-s)*fr_; f=O+f'{name}-{i}{j}.jpg'; prep(k_,f,fc)
            im=Image.open(f); iw,ih=im.size; dx=iw-W; dy=ih-H; rev=((i+j)%2==1)
            xexpr=f"{dx}*(1-t/{d:.3f})" if rev else f"{dx}*t/{d:.3f}"; cf=O+f'{name}-{i}{j}.mp4'
            n=round((acc+d)*30)-round(acc*30); acc+=d
            subprocess.run(['ffmpeg','-nostdin','-y','-v','error','-loop','1','-framerate','30','-i',f,'-frames:v',str(n),'-vf',f"crop={W}:{H}:x='{xexpr}':y={dy//2},format=yuv420p",'-c:v','libx264','-crf','16','-preset','veryfast','-r','30',cf],check=True)
            lst.append(f"file '{cf}'")
    open(O+f'{name}.txt','w').write('\n'.join(lst))
    # ASS
    ass=["[Script Info]","ScriptType: v4.00+","PlayResX: 1080","PlayResY: 1920","","[V4+ Styles]",
     "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
     "Style: Cap,Inter ExtraBold,82,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,6,2,5,60,60,0,1",
     "Style: Hook,Inter ExtraBold,92,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,0,0,3,24,0,8,60,60,300,1",
     "Style: End,Inter ExtraBold,64,&H00E6F4FA,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,0,0,3,22,0,5,60,60,0,1",
     "","[Events]","Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    ass.append(f"Dialogue: 1,{ts(0)},{ts(3.6)},Hook,,0,0,0,,{{\\fad(150,300)}}"+c['hook'].replace('\n','\\N'))
    # caption groups: up to 3 words, break after punctuation
    grp=[];cur=[]
    for w in ws:
        cur.append(w)
        if len(cur)>=3 or w[2][-1] in '.,!?…' : grp.append(cur);cur=[]
    if cur: grp.append(cur)
    for gi,g in enumerate(grp):
        s=g[0][0]-t0; e=(grp[gi+1][0][0]-t0 if gi+1<len(grp) else g[-1][1]-t0+0.4)
        e=min(e,g[-1][1]-t0+0.9)
        txt=' '.join(x[2] for x in g).upper()
        ass.append(f"Dialogue: 0,{ts(max(s,0))},{ts(e)},Cap,,0,0,0,,{{\\pos(540,1240)\\fscx92\\fscy92\\t(0,90,\\fscx100\\fscy100)}}{txt}")
    es=last-t0+0.25
    ass.append(f"Dialogue: 1,{ts(es)},{ts(T)},End,,0,0,0,,{{\\pos(540,900)\\fad(200,0)}}Full film on the channel\\N▶ The Girl in the Valley")
    open(O+f'{name}.ass','w').write('\n'.join(ass))
    out=O+f'{name}-short.mp4'
    fo=max(0,T-0.8)
    subprocess.run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',O+f'{name}.txt',
      '-ss',f'{t0:.3f}','-t',f'{T:.3f}','-i','/tmp/ryp/out.mp4',
      '-filter_complex',f"[0:v]ass={O}{name}.ass,format=yuv420p[v];[1:a]afade=t=in:d=0.25,afade=t=out:st={fo:.3f}:d=0.8[a]",
      '-map','[v]','-map','[a]','-c:v','libx264','-profile:v','high','-pix_fmt','yuv420p','-crf','19','-preset','medium','-c:a','aac','-b:a','160k','-movflags','+faststart','-t',f'{T:.3f}',out],check=True)
    print(name,round(t0,2),round(t1,2),round(T,1))
