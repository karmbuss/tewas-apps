# living-image clips for the Oskoreia film; reuses the engine from the winter film
import json,sys,os
src_=open('/tmp/fhw/live.py').read().split('def cap(n):')[0]; exec(src_)
from multiprocessing import Pool
D='/tmp/und/'; exec(open(D+'imgmap.py').read())
t_=json.load(open(D+'timeline.json')); T_=t_['total']; tl=[list(x) for x in t_['timeline']]
SPLIT={'k14':.55,'k18':.5,'k21':.55,'k17':.5}; ALT={'k14':'14','k18':'26','k21':'22','k17':'17b'}; FIRST={}
nt=[]
for i,(k,s) in enumerate(tl):
    nt.append([k,s])
    if k in SPLIT:
        e=tl[i+1][1]; nt.append([k+'b',s+(e-s)*SPLIT[k]]); M[k+'b']=A%ALT[k]
        if k in FIRST: M[k]=A%FIRST[k]
tl=nt; n_=len(tl)
json.dump(tl,open(D+'tlx.json','w')); Xf=.8; b=[0.0]+[s-.3 for k,s in tl[1:]]+[T_]; json.dump(b,open(D+'b.json','w'))
key=lambda i:f'{i:02d}-{tl[i][0]}'
BASE=lambda k:os.path.splitext(os.path.basename(M[k]))[0]
sn={}
mi={'kr-05b':.4,'kr-08':.35,'kr-10':.25,'kr-14':.3,'kr-15':.25,'kr-17':.3,'kr-17b':.2,'kr-25':.2,'kr-26':.2}
fi={'kr-07','kr-18','kr-20'}
wa={'kr-24':[(0,.55),(1,.55),(1,1),(0,1)],'kr-25':[(0,.31),(.18,.31),(.13,.9),(.5,.97),(.55,.6),(.5,.31),(1,.31),(1,1),(0,1)],'kr-19':[(0,.42),(.25,.42),(.05,.72),(.6,.86),(.8,.7),(.6,.42),(1,.42),(1,1),(0,1)],'kr-23':[(0,.22),(1,.22),(1,1),(0,1)],'kr-17':[(.2,.66),(.9,.66),(.75,1),(.2,1)],'kr-16':[(.36,.8),(.66,.58),(1,.57),(1,1),(.66,1)],'kr-13':[(0,.16),(1,.16),(1,.8),(.8,.6),(.45,.36),(.1,.2),(0,.6)],'kr-14':[(0,.63),(1,.63),(1,1),(0,1)],'kr-15':[(0,.22),(1,.22),(1,1),(.8,1),(.1,.7),(0,.7)],'kr-05b':[(0,.72),(1,.72),(1,1),(0,1)],'kr-12':[(0,.46),(.2,.46),(.2,.8),(.45,.9),(.6,.75),(1,.72),(1,1),(0,1)],'kr-01':[(0,.675),(1,.675),(1,1),(0,1)],'kr-02':[(.72,.2),(1,.2),(1,1),(.66,1)],'kr-05':[(0,.84),(1,.75),(1,1),(0,1)],'kr-06':[(.66,.7),(1,.7),(1,.9),(.8,.9)],'kr-08':[(0,.62),(1,.62),(1,1),(0,1)]}
SNOW={};MIST={};FIRE=set();AURORA=set();WATER={}
for i,(k,_) in enumerate(tl):
    q=BASE(k)
    if q in sn: SNOW[key(i)]=sn[q]
    if q in mi: MIST[key(i)]=mi[q]
    if q in fi: FIRE.add(key(i))
    if q in wa and q!='x': WATER[key(i)]=wa[q]
def load(n):
    k=n[3:]; im=ImageOps.exif_transpose(Image.open(M[k])).convert('RGB')
    r=max(2304/im.width,1296/im.height); im=im.resize((round(im.width*r),round(im.height*r)),Image.LANCZOS)
    x=(im.width-2304)//2; y=(im.height-1296)//2; im=im.crop((x,y,x+2304,y+1296))
    if k=='end': im=ImageEnhance.Brightness(im.filter(ImageFilter.GaussianBlur(7))).enhance(.5)
    im=im.point([min(255,round(255*(v/255)**.84)) for v in range(256)]*3) if k!='end' else im
    return np.asarray(im).copy()
def job(i):
    k=tl[i][0]; o=D+f'clips/{i:02d}.mp4'; tx=()
    if i==0: tx=[(text_layer([('The Kraken',F('Bold',112),None,850),('Fjords & Folklore  ·  Letters from Norway',F('Italic',44),None,975)]),.8,8)]
    if k=='end': tx=[(text_layer([('Fjords & Folklore',F('Bold',112),None,380),('Letters from Norway',F('Italic',52),None,520),('© 2027 Fjords & Folklore  ·  illustrations made with AI',F('Regular',30),None,985)]),.6,99)]
    return clip(key(i),o,(b[i+1]-b[i])+(Xf if i<n_-1 else .5)+.05,tx)
if __name__=='__main__':
    os.makedirs(D+'clips',exist_ok=True); snow_loop(); mist_tex()
    want=[int(a) for a in sys.argv[1:]] or [i for i in range(n_) if os.path.exists(M[tl[i][0]])]
    with Pool(4) as p:
        for r in p.imap_unordered(job,want): print(*r,flush=True)
    print('done')
