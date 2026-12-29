# build-sky.py IN OUT : turns sky photographs (.hdr, CC0, polyhaven.com) into small pictures plus the light each of them gives.
import sys,json,numpy as np
from PIL import Image
IN,OUT=sys.argv[1:3]
def read(f):
    d=open(f,'rb').read();i=d.index(b'\n\n')+2;e=d.index(b'\n',i);h,w=int(d[i:e].split()[1]),int(d[i:e].split()[3]);p=e+1;D=np.frombuffer(d,np.uint8);im=np.empty((h,w,4),np.uint8)
    for y in range(h):
        assert D[p]==2 and D[p+1]==2;p+=4
        for c in range(4):
            x=0;row=im[y,:,c]
            while x<w:
                n=int(D[p]);p+=1
                if n>128:row[x:x+n-128]=D[p];p+=1;x+=n-128
                else:row[x:x+n]=D[p:p+n];p+=n;x+=n
    return im[...,:3].astype(np.float32)*np.ldexp(1.,im[...,3].astype(int)-136)[...,None].astype(np.float32)
info={'skies':[]}
for name,f in(('day','kloofendal_48d_partly_cloudy_puresky'),('evening','belfast_sunset_puresky'),('rain','kloofendal_overcast_puresky'),('night','qwantani_night_puresky')):
    a=read(f'{IN}/{f}.hdr');h,w,_=a.shape;lum=a@np.array([.2126,.7152,.0722],np.float32);lat=(np.arange(h)+.5)/h*np.pi;area=np.sin(lat)[:,None]
    up=slice(0,h//2);mean=float((np.minimum(lum,np.percentile(lum[up],99))*area)[up].sum()/(area[up].sum()*w));a/=mean;lum/=mean
    k=16;blob=lum[:h//2//k*k].reshape(-1,k,w//k,k).mean((1,3));y,x=np.unravel_index(blob.argmax(),blob.shape);sunU=(x+.5)*k/w;sunH=90-(y+.5)*k/h*180
    # Light from every direction as nine numbers a colour (second order spherical harmonics), the sun's own disc left out: the game has its own sun.
    c=np.minimum(a,6);th=lat[:,None];ph=(np.arange(w)+.5)/w*2*np.pi;X=np.sin(th)*np.sin(ph);Y=np.cos(th)*np.ones(w);Z=np.sin(th)*np.cos(ph);B=[.282095*np.ones_like(X),.488603*Y,.488603*Z,.488603*X,1.092548*X*Y,1.092548*Y*Z,.315392*(3*Z*Z-1),1.092548*X*Z,.546274*(X*X-Y*Y)]
    c=c.copy();ground=c[up].mean((0,1))*.32;c[h//2:]=ground
    # upper half only, stored so that bright clouds keep their shape: v = sqrt(c/(1+c))
    half=a[:h//2+16];s=np.sqrt(half/(1+half))
    Image.fromarray(np.clip(s*255+np.random.default_rng(1).uniform(-.5,.5,s.shape),0,255).round().astype(np.uint8)).resize((2048,528),Image.LANCZOS).save(f'{OUT}/Sky-{name}.jpg.bytes','JPEG',quality=90,subsampling=0)
    rim=a[h//2-24:h//2-4].mean((0,1))
    info['skies'].append(dict(name=name,sunU=round(float(sunU),4),sunHeight=round(float(sunH),1),horizon=[round(float(v),4) for v in rim],light=[round(float((c[...,ch]*b*area).sum()*(np.pi/h)*(2*np.pi/w)),5) for ch in range(3) for b in B]))
    print(name,'mean',round(mean,4),'sun at u',round(float(sunU),3),'height',round(float(sunH)),'horizon',np.round(rim,2))
open(f'{OUT}/Skies.json','w').write(json.dumps(info))
