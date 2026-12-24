import sys,numpy as np,cv2
from flame import *
from multiprocessing import Pool
cv2.setNumThreads(1)
K=1920/1672; w,h=int(460*K/1.5),int(500*K/1.5); N=1000
fx=lambda x:(x-40)/460; fy=lambda y:(y-215)/500
# tall fire behind the big log, foot around y=600
A=[(fx(215),.13,.50,0),(fx(245),.15,.70,1.3),(fx(275),.13,.62,2.2),(fx(310),.12,.42,4),(fx(185),.10,.30,5),(fx(250),.22,.36,.7),(fx(300),.18,.30,3.1),(fx(345),.09,.24,2.6)]
# small flames low in the embers, in front and at the sides
B=[(fx(130),.07,.16,1),(fx(165),.08,.13,2.7),(fx(262),.08,.13,4.1),(fx(310),.09,.14,.4),(fx(405),.07,.20,5.2),(fx(440),.05,.13,3)]
xs=np.arange(w); FA=Flame(w,h,A,np.interp(xs,[0,fx(180)*w,fx(250)*w,fx(370)*w,w],[fy(615),fy(605),fy(590),fy(620),fy(640)]).astype(np.float32)/1.0,5); FB=Flame(w,h,B,np.interp(xs,[0,fx(130)*w,fx(260)*w,fx(320)*w,fx(420)*w,w],[fy(670),fy(668),fy(675),fy(688),fy(655),fy(655)]).astype(np.float32),19)
r=np.random.default_rng(4); SP=[dict(x=r.uniform(.28,.62),k=int(r.integers(3,8)),p=r.random(),d=r.uniform(-.10,.16),h=r.uniform(.45,.8),r=r.uniform(.7,1.4),w=int(r.integers(9,25))) for _ in range(9)]
def fr(f):
    u=f/N; c=FA(u)[0]+FB(u)[0]*.75; o=np.zeros((h,w),np.uint8)
    for s in SP:
        q=(u*s['k']+s['p'])%1
        if q<.42:       # short life, then a pause
            v=q/.42; x=(s['x']+s['d']*v+.012*np.sin(TAU*s['w']*u))*w; y=(fy(560)-s['h']*v**.85)*h; cv2.circle(o,(int(x*16),int(y*16)),int(s['r']*16),int(255*min(1,v*8)*(1-v)**.7),-1,cv2.LINE_AA,4)
    o=cv2.GaussianBlur(o,(0,0),.7).astype(np.float32)[...,None]/255*1.5
    return np.clip(c+o*np.float32([255,150,50]),0,255).astype(np.uint8)
if __name__=='__main__':
    a=np.lib.format.open_memmap('fire2.npy',mode='w+',dtype=np.uint8,shape=(N,h,w,3))
    with Pool(4) as p:
        for i,x in enumerate(p.imap(fr,range(N),chunksize=10)): a[i]=x
    a.flush(); print('fire ok',a.shape)
