# base plate: painted tall flames taken out of the hearth, small lantern flame dimmed; loop of flames + sparks -> fire.npy
import cv2,numpy as np,sys
from PIL import Image
from flame import *
K=1920/1672; S=lambda v:int(v*K)
im=np.asarray(Image.open('cab-01.png').convert('RGB').resize((1920,1081),Image.LANCZOS))[:1080].copy()
P=lambda *p:(np.array(p,np.float32)*K).round().astype(np.int32)
# region of tall flames above the logs
fm=np.zeros(im.shape[:2],np.uint8); cv2.fillPoly(fm,[P((172,350),(235,305),(300,330),(345,395),(352,480),(362,545),(345,560),(310,540),(222,532),(196,560),(160,590),(130,585),(165,520))],255)
fm=cv2.dilate(fm,np.ones((9,9),np.uint8)); small=cv2.resize(im,(960,540),interpolation=cv2.INTER_AREA); sm=cv2.resize(fm,(960,540),interpolation=cv2.INTER_NEAREST)
bg=cv2.inpaint(small,sm,9,cv2.INPAINT_TELEA); bg=cv2.GaussianBlur(bg,(0,0),7); bg=cv2.resize(bg,(1920,1080),interpolation=cv2.INTER_CUBIC).astype(np.float32)
Y,X=np.mgrid[0:1080,0:1920].astype(np.float32); r=np.random.default_rng(2); nz=cv2.GaussianBlur(r.normal(0,1,(1080,1920)).astype(np.float32),(0,0),5)*8+cv2.GaussianBlur(r.normal(0,1,(1080,1920)).astype(np.float32),(0,0),22)*26
tgt=np.float32([88,34,12])*(np.clip((Y-S(300))/(S(560)-S(300)),0,1)[...,None]*.95+.35); bg=(.45*bg+.55*tgt)*(1+nz[...,None]*.13)
a=cv2.GaussianBlur(fm,(0,0),9).astype(np.float32)[...,None]/255; o=im*(1-a)+np.clip(bg,0,255)*a
# lantern flame off
g=np.exp(-((X-S(775))**2/(2*24**2)+(Y-S(274))**2/(2*20**2)))[...,None]; hot=np.clip((im[...,0:1].astype(np.float32)-95)/60,0,1); o=o*(1-.72*g*hot)
Image.fromarray(np.clip(o,0,255).astype(np.uint8)).save('base.png')
# logs in front of the flames
HX0,HX1,HY0,HY1=S(40),S(500),S(215),S(715); occ=np.ones((1080,1920),np.float32); lg=np.zeros((1080,1920),np.uint8)
for p in [P((199,560),(204,545),(224,537),(330,566),(437,606),(447,622),(441,658),(424,685),(402,680),(330,650),(262,618),(212,590)),P((138,600),(146,583),(162,577),(215,592),(258,612),(250,628),(205,648),(170,640),(145,622)),P((308,545),(338,541),(362,584),(330,570)),P((140,705),(150,685),(215,652),(250,640),(240,662),(190,695),(155,720)),P((84,695),(120,688),(118,715),(85,716))]: cv2.fillPoly(lg,[p],255)
occ=1-.93*cv2.GaussianBlur(lg,(0,0),2.2).astype(np.float32)/255; np.save('occ.npy',occ[HY0:HY1,HX0:HX1,None])
