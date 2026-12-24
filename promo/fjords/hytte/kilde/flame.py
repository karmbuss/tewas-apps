import numpy as np,cv2
TAU=6.283185
def tilenoise(h,w,sy,sx,seed):   # tiles vertically and horizontally
    r=np.random.default_rng(seed); gh,gw=max(2,round(h/sy)),max(2,round(w/sx)); g=r.random((gh,gw),np.float32)
    g=np.pad(g,((3,3),(3,3)),mode='wrap'); big=cv2.resize(g,((gw+6)*8*max(1,round(w/gw/8)),(gh+6)*8*max(1,round(h/gh/8))),interpolation=cv2.INTER_CUBIC)
    a,b=big.shape[0]*3//(gh+6),big.shape[1]*3//(gw+6); big=big[a:a+big.shape[0]*gh//(gh+6),b:b+big.shape[1]*gw//(gw+6)]
    return cv2.resize(big,(w,h),interpolation=cv2.INTER_AREA)
class Flame:
    """looping log fire. tongues=[(centre x 0..1, half width, height 0..1, phase)], base profile y (0..1) as function"""
    def __init__(s,w,h,tongues,base,seed=3,TH=512):
        s.w,s.h,s.TH=w,h,TH; s.t=tongues; s.y,s.x=np.mgrid[0:h,0:w].astype(np.float32)
        s.n1=tilenoise(TH,w,64,w/7,seed); s.n2=tilenoise(TH,w,30,w/15,seed+1); s.n3=tilenoise(TH,w,96,w/4,seed+2)
        s.by=base*h   # array w: flame foot per column
    def tex(s,n,k,u,jx=None):
        yy=(s.y*(s.TH/s.h)*.9+u*k*s.TH)%s.TH; xx=(s.x if jx is None else s.x+jx)%s.w
        return cv2.remap(np.vstack([n,n[:2]]),xx.astype(np.float32),yy.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    def __call__(s,u,gain=1.0):
        w,h=s.w,s.h
        up=np.clip((s.by[None]-s.y)/h,-.2,1.2)       # height above foot
        T=np.zeros((h,w),np.float32)
        for i,(cx,hw,ht,ph) in enumerate(s.t):       # each tongue is its own thin, see-through sheet
            H=ht*gain*(1+.18*np.sin(TAU*(17+5*i)*u+ph)+.12*np.sin(TAU*(43+7*i)*u+ph*2)); v=np.clip(up/max(H,.05),0,1.6)
            off=(i*.37)%1
            a=s.tex(s.n3,20+2*i,u+off/(20+2*i))-.5; b=s.tex(s.n1,30+3*i,u+off/(30+3*i))-.5; jx=(a*.30+b*.10)*w*np.clip(v*1.3,0,1.2)
            c=cx*w+jx+w*.02*np.sin(TAU*(17+5*i)*u+ph)*np.clip(v*2,0,1)
            wd=hw*w*np.clip(np.minimum(.55+2.2*v,1.12-.98*v**1.15),.03,1); r=np.abs(s.x-c)/wd
            e=np.clip(1-r,0,1)
            n=s.tex(s.n1,38+3*i,u+off/(38+3*i),jx); m=s.tex(s.n2,48+2*i,u+off/(48+2*i),jx)
            dens=np.clip(e*1.7,0,1)**.8*(.32+.55*np.exp(-((r-.62)/.26)**2)+.35*m)*np.clip(1.15-v,0,1)**.7
            dens*=np.clip((n-.30-.42*(v-.45))*3.2,.10,1)*np.clip(1+up*22,0,1)*np.clip(.35+v*3.5,0,1)
            T=T+dens*.62*(1+.12*np.sin(TAU*(71+9*i)*u+ph))
        T=cv2.GaussianBlur(T,(0,0),max(.6,w/520)); q=1-np.exp(-T*1.55)
        col=np.dstack([np.clip(q*1.9,0,1)*255,np.clip(q*1.25-.10,0,1)**1.35*235,np.clip(q*1.25-.52,0,1)**1.5*175])
        return col.astype(np.float32),q
