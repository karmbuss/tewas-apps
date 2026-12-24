import cv2,numpy as np,subprocess,sys,os,math
from PIL import Image,ImageDraw,ImageFont,ImageFilter
cv2.setNumThreads(1); W,H=1920,1080; FPS=25; L=40; N=FPS*L; K=1920/1672; TAU=6.283185
src=np.asarray(Image.open('/tmp/cab3/base.png').convert('RGB'))
P=lambda *p:(np.array(p,np.float32)*K).round().astype(np.int32)
PANES=[P((981,67),(1238,66),(1238,279),(981,279)),P((1281,65),(1540,64),(1538,279),(1281,279)),P((981,299),(1237,298),(1236,531),(981,532)),P((1279,297),(1537,297),(1537,468),(1511,470),(1508,532),(1279,532))]
m=np.zeros((H,W),np.uint8)
for p in PANES: cv2.fillPoly(m,[p],255)
dist=cv2.distanceTransform(m,cv2.DIST_L2,3)
c=np.zeros((H,W),np.uint8); q=(slice(int(438*K),int(540*K)),slice(int(1046*K),int(1106*K))); z=src[q].astype(np.int16)
w0=((z[...,0]-z[...,2])>10).astype(np.uint8)*255; w0=cv2.morphologyEx(w0,cv2.MORPH_CLOSE,np.ones((7,7),np.uint8)); c[q]=w0
cm=cv2.GaussianBlur(c,(0,0),1.2).astype(np.float32)/255
win=cv2.GaussianBlur(m,(0,0),1.3).astype(np.float32)/255*(1-cm)
x0,x1,y0,y1=int(970*K),int(1550*K),int(54*K),int(543*K); BX=(slice(y0,y1),slice(x0,x1)); bw,bh=x1-x0,y1-y0
wb=win[BX][...,None]; d=dist[BX]; inner=np.clip((d-6)/50,0,1)
sb=src[BX].astype(np.float32); lum=(sb@np.float32([.3,.59,.11]))/255
lb=cv2.GaussianBlur(lum,(0,0),1.6); yy,xx=np.mgrid[0:bh,0:bw].astype(np.float32)
sky=np.clip((lb-.17)/.05,0,1)*np.clip((276*K-y0-yy)/12,0,1); tree=np.clip((.24-lb)/.08,0,1)*(1-sky)
GX,GY=(1075*K-x0),(455*K-y0); cg=np.exp(-((xx-GX)**2+(yy-GY)**2)/(2*95**2))[...,None]*np.float32([1,.55,.2])
def grade(g):   # 0 dusk, 1 blue hour, 2 night
    a=sb.copy(); l3=lum[...,None]
    A=np.minimum(a*np.float32([1.62,1.36,1.16])+np.float32([14,8,8]),250); B=a*np.float32([.98,.94,.92]); C=a*np.float32([.60,.52,.46])
    r=A*(1-g)+B*g if g<=1 else B*(2-g)+C*(g-1)
    return r+cg*(10+14*g)*(.4+lum[...,None])
def interior(g): return 1.06-.06*g
# light map for the unseen fire (from lower right) and candle
Y,X=np.mgrid[0:H//8,0:W//8].astype(np.float32)*8
fire=.42+1.0*np.exp(-((X-300*K)**2/(2*420**2)+(Y-540*K)**2/(2*360**2))); can=np.exp(-((X-1075*K)**2+(Y-460*K)**2)/(2*200**2)); lamp=np.exp(-((X-775*K)**2+(Y-255*K)**2)/(2*190**2))
def flick(t,s,hs): return sum(a*math.sin(TAU*h*t/L+s*i*1.7+i) for i,(h,a) in enumerate(hs))
rng=np.random.default_rng(11); LAY=[]
for cnt,rad,k,mx,br,bl in ((700,1.1,6,3,150,.6),(300,2.1,10,4,190,.8),(80,3.9,16,6,150,2.2)):
    LAY.append(dict(x=rng.uniform(0,bw,cnt),y=rng.uniform(0,bh+30,cnt),a=rng.uniform(4,16,cnt),p=rng.uniform(0,TAU,cnt),h=rng.integers(3,9,cnt),r=rad*rng.uniform(.7,1.3,cnt),k=np.maximum(2,k+rng.integers(-1,2,cnt)),m=mx+rng.integers(0,2,cnt),b=br*rng.uniform(.5,1,cnt),bl=bl))
def snow(f):
    u=f/N; O=np.zeros((bh,bw),np.uint8)
    for q in LAY:
        s=np.zeros((bh,bw),np.uint8); y=(q['y']+u*q['k']*(bh+30))%(bh+30)-15; x=(q['x']+u*q['m']*bw+q['a']*np.sin(TAU*q['h']*u+q['p']))%bw
        for i in range(len(x)): cv2.circle(s,(int(x[i]*16),int(y[i]*16)),int(q['r'][i]*16),int(q['b'][i]),-1,cv2.LINE_AA,4)
        O=cv2.add(O,cv2.GaussianBlur(s,(0,0),q['bl']))
    return O
fl=(slice(int(425*K),int(500*K)),slice(int(1042*K),int(1108*K))); fh,fw=src[fl].shape[:2]; fy,fx=np.mgrid[0:fh,0:fw].astype(np.float32); BY=464*K-425*K; fa=np.clip((BY-fy)/(fh*.6),0,1); fa_=np.clip((fh*.92-fy)/(fh*.6),0,1)*np.clip(1-np.abs(fx-fw/2)/(fw*.48),0,1)
sm=lambda t,a,b:float(np.clip((t-a)/(b-a),0,1)**2*(3-2*np.clip((t-a)/(b-a),0,1)))
def glow(cx,cy,r,col,amp): return np.exp(-((xx-cx)**2+(yy-cy)**2)/(2*r*r))[...,None]*np.float32(col)*amp
def sil(fn,w):          # black silhouette on white -> alpha
    k=255-cv2.imread(fn,0); ys,xs=np.where(k>128); k=k[max(0,ys.min()-6):ys.max()+6,max(0,xs.min()-6):xs.max()+6]; h=int(k.shape[0]*w/k.shape[1]); return cv2.GaussianBlur(cv2.resize(k,(w,h),interpolation=cv2.INTER_AREA),(0,0),.8).astype(np.float32)/255
def put(a,cx,cy):       # sprite with sub-pixel placement, left/top at cx,cy
    M=np.float32([[1,0,cx],[0,1,cy]]); return cv2.warpAffine(a,M,(bw,bh),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=0)
def shape(pts,cx,cy,s,blur):
    M=np.zeros((bh,bw),np.uint8)
    for p in pts: cv2.fillPoly(M,[np.array([((cx+a*s)*16,(cy+b*s)*16) for a,b in p],np.int32)],255,cv2.LINE_AA,4)
    return cv2.GaussianBlur(M,(0,0),blur).astype(np.float32)[...,None]/255
NB=[[(-9,0),(-10,-20),(-6,-30),(6,-30),(10,-20),(9,0)]]; NH=[[(-7,-28),(7,-28),(3,-40),(-4,-55),(-3,-40)]]; NBD=[[(-4,-28),(5,-28),(1,-14)]]
TROLL=[[(-104,200),(-97,130),(-90,60),(-78,8),(-60,-28),(-40,-48),(-14,-58),(16,-56),(44,-44),(62,-22),(76,14),(88,64),(96,130),(104,200)],[(-6,-50),(-14,-74),(-10,-98),(2,-114),(9,-111),(14,-122),(20,-112),(27,-120),(31,-110),(40,-104),(46,-92),(62,-86),(72,-76),(70,-70),(54,-70),(48,-60),(36,-46)]]
TROLL=[[(-x,y) for x,y in p] for p in TROLL]
FR='/usr/share/fonts/truetype/liberation/LiberationSerif-'
def text(lines):
    im=Image.new('L',(W,H),0); d=ImageDraw.Draw(im)
    for t,st,s,y in lines: f=ImageFont.truetype(FR+st+'.ttf',s); d.text((96,y),t,font=f,fill=255)
    a=np.asarray(im).astype(np.float32)/255; sh=np.clip(np.asarray(im.filter(ImageFilter.GaussianBlur(11))).astype(np.float32)/255*2.2,0,.85); return a,sh
def frost():
    im=Image.new('L',(bw,bh),0); d=ImageDraw.Draw(im); f=ImageFont.truetype(FR+'Italic.ttf',74); ox=int(P((998,0))[0][0])-x0; d.text((ox+6,int(118*K)-y0),'god natt',font=f,fill=255); return cv2.GaussianBlur(np.asarray(im),(0,0),1.6).astype(np.float32)[...,None]/255
def unit(name,g0,g1,ev=None,lit=0):
    out=f'u/{name}.mp4'
    if os.path.exists(out): return name
    pr=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','25','-i','-','-c:v','libx264','-preset','fast','-crf','24','-g','250','-bf','2','-flags','+cgop','-threads','1','-pix_fmt','yuv420p','-profile:v','high','-video_track_timescale','12800',out+'.t.mp4'],stdin=subprocess.PIPE)
    G=grade(g0) if g0==g1 else None; tx=text([('Fjords & Folklore','Italic',44,770),('Keep an eye on the window','Bold',84,825),('One evening in a Norwegian cabin. You are not quite alone.','Italic',42,930)]) if ev=='intro' else None
    fz=frost() if ev=='natt' else None; gc=None
    for f in range(N):
        t=f/FPS; u=f/N; g=g0+(g1-g0)*u
        if G is None and f%5==0: gc=grade(g)
        w=(G if G is not None else gc).copy()
        dip=1.0; cf=1+flick(t,.7,[(41,.05),(73,.035),(127,.03),(9,.05)]); ff=flick(t,1.9,[(29,.05),(53,.05),(97,.04),(171,.025),(5,.05)])
        lp=lit*(1+.4*flick(t,3.1,[(17,.06),(43,.05)]))
        if ev=='lantern':       # somebody walks past with a light
            a=sm(t,3,6)*(1-sm(t,32,36)); cx=bw*(-.02+1.04*(t-3)/33); cy=bh*.79+5*math.sin(t*4.2)-8*math.sin(t*.35); v=1-.9*tree; w+=(glow(cx,cy,5,(255,190,95),1.5*a)+glow(cx,cy,34,(255,140,50),.55*a)+glow(cx,cy+16,70,(200,95,30),.25*a))*v[...,None]
        if ev=='eyes':
            b=1.0
            for q in (13.2,13.7,20.1): b*=min(1,abs(t-q)/.13)
            a=sm(t,6,9)*(1-sm(t,25,25.4))*b; ex=1168*K-x0-6*sm(t,16,18); ey=376*K-y0
            for s in (-8,8): w+=glow(ex+s,ey,2.6,(225,240,150),1.1*a)+glow(ex+s,ey,8,(120,150,60),.35*a)
        if ev in('nisse','nisse2'):
            r=ev=='nisse2'; p=(t-5)/27; A=NIS[:,::-1] if r else NIS; cx=(bw*(1.02-1.12*p) if not r else bw*(-.12+.42*min(p*1.6,1)+.80*max(0,(p-.75)/.25)*(p>.75))); cy=446*K+34-y0-A.shape[0]-abs(math.sin(t*3.4))*4
            walk=1 if not r or p<.625 or p>.75 else 0; ang=3.2*math.sin(t*3.4)*walk
            if 4<t<34:
                hh,ww=A.shape[:2]; M=cv2.getRotationMatrix2D((ww/2,hh),ang,1); M[0,2]+=cx; M[1,2]+=cy; Q=cv2.warpAffine(A,M.astype(np.float32),(bw,bh),flags=cv2.INTER_LINEAR,borderValue=0); al=Q[...,3:]; k=[.62,.47,.38][int(round(g))]; col=Q[...,:3]*np.float32([k,k,k*1.12])
                w=w*(1-al)+col; w*=1-.45*np.exp(-((xx-cx-ww/2)**2/(2*(ww*.42)**2)+(yy-cy-hh-2)**2/(2*5**2)))[...,None]*(1-al); lx=cx+ww*(NLX if not r else 1-NLX); ly=cy+hh*NLY; w+=glow(lx,ly,30,(255,130,40),.38*(1+.12*math.sin(t*9)))+glow(lx,ly,5,(255,190,100),.7)
        if ev=='troll':
            p=sm(t,4,34); cx=bw*(1.08-1.62*p); cy=17-5*abs(math.sin(t*1.15)); M=put(TR,cx,cy)*sky; w=w*(1-.86*M[...,None]); a=sm(t,9,10)*(1-sm(t,30,31))*min(1,abs(t-12.6)/.14)*min(1,abs(t-24.4)/.14); hx,hy=cx+TR.shape[1]*TEX,cy+TR.shape[0]*TEY
            w+=(glow(hx,hy,2.4,(255,225,120),1.1*a)+glow(hx,hy,8,(200,130,40),.4*a))*sky[...,None]
        if ev=='riders':
            cx=bw+20-(bw+RI.shape[1]+40)*(t-4)/30; cy=10+9*math.sin(t*.4)+3*math.sin(t*2.1); Mk=put(RI,cx,cy); fl_=1+.9*sm(t,3,8)*(1-sm(t,30,36)); w*=(1+(fl_-1)*sky[...,None]); w*=(1-.9*(Mk*sky)[...,None])
        if ev=='draught': dip=1-.88*sm(t,9,10.2)*(1-sm(t,16,17.5)); cf*=dip; ff+=.25*sm(t,16.5,17.2)*(1-sm(t,18,22))-.18*sm(t,9,10)*(1-sm(t,16,17))
        if ev=='lamp': lp=(sm(t,8,8.4)*.35*(1-sm(t,8.8,9.2))+sm(t,12,15))*(1+.4*flick(t,3.1,[(17,.06),(43,.05)]))
        if ev=='natt': a=sm(t,3,12); w+=fz*a*np.float32([150,175,205])*.75
        w+=cg*(cf-1)*(10+14*g)*(.4+lum[...,None]) if True else 0
        S=snow(f).astype(np.float32)[...,None]*(.25+.75*inner[...,None])*(.95-.1*g)*(1+.35*math.sin(TAU*2*u)+.2*math.sin(TAU*5*u+1)); w+=S*np.float32([.92,.96,1.04])*.8
        # interior light
        gm=interior(g)*(1+ff*fire*1.1+(cf-1)*(1.4 if ev!='draught' else .8)*can); gm=np.dstack([gm+lp*lamp*1.55,gm+lp*lamp*1.18,gm+lp*lamp*.6]).astype(np.float32); gm=cv2.resize(gm,(W,H),interpolation=cv2.INTER_LINEAR)
        fr=cv2.multiply(src,gm,dtype=cv2.CV_8U)
        fr[BX]=np.clip(fr[BX]*(1-wb)+w*wb,0,255).astype(np.uint8)
        hb=fr[HB]; sh=np.sin(hy_/8.5+TAU*52*u+np.sin(hx_/17+TAU*9*u)*1.5)*2.6+np.sin(hy_/4.3+TAU*81*u+hx_/23)*1.2; hb=cv2.remap(hb,(hx_+sh*EMB).astype(np.float32),(hy_+np.sin(hx_/11+TAU*37*u)*1.8*EMB).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
        fr[HB]=np.clip(hb*(1+EMB*(.20*np.sin(hx_/26+TAU*31*u+np.sin(hy_/19+TAU*11*u)*2)+.13*np.sin(hx_/13-TAU*47*u)-.04))[...,None],0,255).astype(np.uint8)
        A8=cv2.resize(FL[f],(FHw,FHh),interpolation=cv2.INTER_LINEAR).astype(np.float32); gn=(1+ff*.5)*(dip*.55+.45); A8*=OCC*gn*np.clip(hy_/45,0,1)[...,None]; bb=fr[HB].astype(np.float32); fr[HB]=np.clip(bb+A8*(1-bb/330),0,255).astype(np.uint8)
        # flame
        dx=3.0*math.sin(TAU*57*u)+2.0*math.sin(TAU*89*u+1)+1.5*np.sin(fy/7-t*9); st=1+.05*math.sin(TAU*71*u)+.04*math.sin(TAU*23*u+2)
        if ev=='draught': st*=max(.3,dip**.5); dx=dx*(1+1.6*(1-dip))
        dx=dx*fa; mx=(fx+dx).astype(np.float32); my=np.where(fy<BY,BY-(BY-fy)/st,fy).astype(np.float32)
        Fl=cv2.remap(src[fl],mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).astype(np.float32); Al=cv2.remap(cm[fl],mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=0)[...,None]
        bg=w[fl[0].start-y0:fl[0].stop-y0,fl[1].start-x0:fl[1].stop-x0]; gf=np.where(fy<BY,1.0 if dip>.99 else .55+.45*dip,1+(cf-1)*.8)[...,None]
        fr[fl]=np.clip(bg*(1-Al)+Fl*Al*gf,0,255).astype(np.uint8)
        if lp>0.01:
            q=(slice(int(160*K),int(350*K)),slice(int(690*K),int(860*K))); a,b=np.mgrid[q[0],q[1]].astype(np.float32); z=np.exp(-((b-775*K)**2/(2*9**2)+(a-268*K)**2/(2*19**2)))*1.0+.35*np.exp(-((b-775*K)**2+(a-255*K)**2)/(2*48**2)); fr[q]=np.clip(fr[q]+z[...,None]*np.float32([255,175,80])*min(1.2,lp),0,255).astype(np.uint8)
        if tx: 
            a=sm(t,1.5,3)*(1-sm(t,12,14)); 
            if a>0: A,Q=tx; r=slice(740,1010); fr[r]=(fr[r]*(1-Q[r][...,None]*a)*(1-A[r][...,None]*a)+A[r][...,None]*a*np.float32([252,247,236])).astype(np.uint8)
        if ev=='natt' and t>32: fr=cv2.convertScaleAbs(fr,alpha=1-sm(t,32,39))
        if ev=='intro' and t<1.5: fr=cv2.convertScaleAbs(fr,alpha=sm(t,0,1.5))
        if PREV is not None:
            if f in PREV: cv2.imwrite(f'pv-{name}-{f//FPS:02d}.jpg',cv2.resize(fr,(960,540),interpolation=cv2.INTER_AREA)[...,::-1])
        pr.stdin.write(fr.tobytes())
    pr.stdin.close(); assert pr.wait()==0; os.rename(out+'.t.mp4',out); return name
PREV={FPS*k for k in (6,11,15,20,28)}
UN={'intro':(0,0,'intro',0),'A':(0,0,None,0),'nisse':(0,0,'nisse',0),'AB':(0,1,None,0),'B':(1,1,None,0),'lantern':(1,1,'lantern',0),'troll':(1,1,'troll',0),'BC':(1,2,None,0),'C':(2,2,None,0),'eyes':(2,2,'eyes',0),'draught':(2,2,'draught',0),'riders':(2,2,'riders',0),'lamp':(2,2,'lamp',0),'CL':(2,2,None,1),'nisse2':(2,2,'nisse2',1),'natt':(2,2,'natt',1)}
TR=sil('sp-troll.png',335); RI=sil('sp-riders.png',900); TEX,TEY=.112,.205
def cut(fn,h):
    k=cv2.imread(fn)[...,::-1].astype(np.float32); d=255-k.min(2); al=np.clip((d-14)/40,0,1); n,lab,st,_=cv2.connectedComponentsWithStats((al>.4).astype(np.uint8)); b=1+int(np.argmax(st[1:,4])); mk=cv2.dilate((lab==b).astype(np.uint8),np.ones((3,3))); ct,_=cv2.findContours(mk,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); fill=np.zeros_like(mk); cv2.drawContours(fill,ct,-1,1,-1); fill=cv2.erode(fill,np.ones((3,3))).astype(np.float32); x,y,ww,hh=st[b][:4]; q=np.dstack([k*fill[...,None],fill])[y:y+hh,x:x+ww]; return cv2.resize(q,(int(ww*h/hh),h),interpolation=cv2.INTER_AREA)
NIS=cut('sp-nisse.png',118); NLX,NLY=.10,.62
HX0,HX1,HY0,HY1=int(40*K),int(500*K),int(215*K),int(715*K); HB=(slice(HY0,HY1),slice(HX0,HX1)); FHw,FHh=HX1-HX0,HY1-HY0
FL=np.load('/tmp/cab3/fire2.npy',mmap_mode='r'); OCC=np.load('/tmp/cab3/occ.npy')
hy_,hx_=np.mgrid[0:FHh,0:FHw].astype(np.float32); z=src[HB].astype(np.float32); EMB=np.clip((z[...,0]-150)/60,0,1)*np.clip((z[...,0]-z[...,2]-70)/50,0,1)*np.clip((hy_-(560*K-HY0))/30,0,1)*OCC[...,0]*np.clip((480*K-HX0-hx_)/20,0,1); EMB=cv2.GaussianBlur(EMB,(0,0),2.5)
def go(n): return unit(n,*UN[n])
if __name__=='__main__':
    from multiprocessing import Pool
    with Pool(4) as p:
        for r in p.imap_unordered(go,sys.argv[1:] or list(UN)): print(r,flush=True)
    print('done')
