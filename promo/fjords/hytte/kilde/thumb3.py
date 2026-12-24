import sys; sys.argv=['x']
exec(open('/tmp/cab3/cab3.py').read().split("PREV={")[0]); exec("TR=None")
s=open('/tmp/cab3/cab3.py').read(); a=s.index("TR=sil("); b=s.index("def go(n)"); exec(s[a:b])
g=.75; w=grade(g)*1.06; TR=sil('sp-troll.png',500); cx,cy=bw*.27,6; M=put(TR,cx,cy)*np.clip(sky+.75*(yy<330*K-y0),0,1); M*=(yy<290*K-y0); w=w*(1-.93*M[...,None])
hx,hy=cx+TR.shape[1]*TEX,cy+TR.shape[0]*TEY; w+=glow(hx,hy,5,(255,230,130),1.5)+glow(hx,hy,16,(230,150,50),.7)
w+=snow(300).astype(np.float32)[...,None]*(.25+.75*inner[...,None])*.75
fr=np.clip(src*1.16,0,255).astype(np.uint8); fr[BX]=np.clip(fr[BX]*(1-wb)+w*wb,0,255).astype(np.uint8)
A8=cv2.resize(FL[506],(FHw,FHh)).astype(np.float32)*OCC*np.clip(hy_/45,0,1)[...,None]*1.1; bb=fr[HB].astype(np.float32); fr[HB]=np.clip(bb+A8*(1-bb/330),0,255).astype(np.uint8)
Image.fromarray(fr[0:1012,60:1859]).save('thbase.png')
