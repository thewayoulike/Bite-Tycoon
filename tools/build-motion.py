import sys,re,glob,os,numpy as np
def rot(ax,d):
    c,s=np.cos(np.radians(d)),np.sin(np.radians(d));z=np.zeros_like(c);o=np.ones_like(c)
    m={'X':[o,z,z,z,c,-s,z,s,c],'Y':[c,z,s,z,o,z,-s,z,c],'Z':[c,-s,z,s,c,z,z,z,o]}[ax]
    return np.stack(m,-1).reshape(-1,3,3)
def load(f):
    L=open(f).read().replace('\r','').split('\n');names=[];par=[];off=[];ch=[];stack=[];i=0;end=False
    while not L[i].startswith('MOTION'):
        t=L[i].split();i+=1
        if not t:continue
        if t[0] in('ROOT','JOINT'):names.append(t[1]);par.append(stack[-1] if stack else -1);cur=len(names)-1;ch.append([])
        elif t[0]=='End':cur=-2
        elif t[0]=='{':stack.append(cur)
        elif t[0]=='}':stack.pop()
        elif t[0]=='OFFSET' and stack[-1]>=0:off.append([float(x) for x in t[1:4]])
        elif t[0]=='CHANNELS':ch[-1]=t[2:]
    n=int(L[i+1].split()[1]);D=np.array([[float(x) for x in l.split()] for l in L[i+3:i+3+n]])
    P=[];R=[];k=0
    for j,nm in enumerate(names):
        r=np.tile(np.eye(3),(n,1,1));p=np.tile(np.array(off[j]),(n,1)).astype(float)
        for c in ch[j]:
            v=D[:,k];k+=1
            if c.endswith('position'):p[:,'XYZ'.index(c[0])]=v if par[j]<0 else p[:,'XYZ'.index(c[0])]
            else:r=r@rot(c[0],v)
        if par[j]<0:P.append(p);R.append(r)
        else:q=par[j];P.append(P[q]+np.einsum('nij,nj->ni',R[q],p));R.append(R[q]@r)
    return names,np.stack(P,1),np.stack(R,1)
# ---- cut, straighten, loop and pack ----
IN,OUT,SHEET=sys.argv[1:4]
B='Hips Spine1 Head'.split();LIMB=[('LeftUpLeg','LeftLeg'),('RightUpLeg','RightLeg'),('LeftLeg','LeftFoot'),('RightLeg','RightFoot'),('LeftArm','LeftForeArm'),('RightArm','RightForeArm'),('LeftForeArm','LeftHand'),('RightForeArm','RightHand'),('LeftFoot','LeftToeBase'),('RightFoot','RightToeBase')]
def quat(R):
    q=np.empty((len(R),4))
    for i,m in enumerate(R):
        K=np.array([[m[0,0]-m[1,1]-m[2,2],0,0,0],[m[0,1]+m[1,0],m[1,1]-m[0,0]-m[2,2],0,0],[m[0,2]+m[2,0],m[1,2]+m[2,1],m[2,2]-m[0,0]-m[1,1],0],[m[2,1]-m[1,2],m[0,2]-m[2,0],m[1,0]-m[0,1],m[0,0]+m[1,1]+m[2,2]]])/3
        w,v=np.linalg.eigh(K);q[i]=v[:,3]
        if (i and q[i]@q[i-1]<0) or (not i and q[i][3]<0):q[i]*=-1
    return q
def feature(f,walk,span=None):
    """One row a frame at 30 fps, turned to face +z with left at -x (Unity), lengths in leg lengths."""
    N,P,R=load(f);P=P[::4];R=R[::4];ix=N.index
    if span:P=P[span[0]:span[1]];R=R[span[0]:span[1]]
    leg=np.mean([np.linalg.norm(P[0,ix(a+'UpLeg')]-P[0,ix(a+'Leg')])+np.linalg.norm(P[0,ix(a+'Leg')]-P[0,ix(a+'Foot')]) for a in('Left','Right')])
    h=P[:,0];n=len(P);t=np.arange(n)
    if walk=='swim':d=np.median(P[:,ix('Head')]-h,0);yaw=np.full(n,np.arctan2(d[0],d[2]));walk=False
    elif walk:d=h[-1]-h[0];yaw=np.full(n,np.arctan2(d[0],d[2]))
    else:
        fw=R[:,0]@np.array([0,0,1.]);y=np.unwrap(np.arctan2(fw[:,0],fw[:,2]));k=45;pad=np.pad(y,k,mode='edge');yaw=np.convolve(pad,np.ones(2*k+1)/(2*k+1),'valid') if walk is None else np.full(n,np.median(y))
    c,s,z,o=np.cos(-yaw),np.sin(-yaw),np.zeros(n),np.ones(n);Y=np.stack([c,z,s,z,o,z,-s,z,c],-1).reshape(-1,3,3)
    M=np.diag([-1.,1,1]);out=[]
    path=h.copy()
    if walk:
        for a in(0,2):path[:,a]=np.polyval(np.polyfit(t,h[:,a],1),t)
    else:path[:]=h[-1] if walk is False else h.mean(0)
    sway=np.einsum('nij,nj->ni',Y,(h-path))/leg;sway[:,1]=h[:,1]/leg;sway[:,0]*=-1;out.append(sway)
    for b in B:out.append(quat(M@Y@R[:,ix(b)]@M))
    for a,b in LIMB:
        v=np.einsum('nij,nj->ni',Y,P[:,ix(b)]-P[:,ix(a)]);v/=np.linalg.norm(v,axis=1)[:,None];v[:,0]*=-1;out.append(v)
    speed=np.linalg.norm(np.gradient(h[:,[0,2]],axis=0),axis=1)*30/leg
    return np.concatenate(out,1),speed
def renorm(F):
    F=F.copy()
    for i in range(3):F[:,3+4*i:7+4*i]/=np.linalg.norm(F[:,3+4*i:7+4*i],axis=1)[:,None]
    for i in range(10):F[:,15+3*i:18+3*i]/=np.linalg.norm(F[:,15+3*i:18+3*i],axis=1)[:,None]
    return F
def loop(F,speed,lo,hi,calm=None):
    best=(9e9,)
    G=np.concatenate([F,np.gradient(F,axis=0)*4],1)
    for T in range(lo,min(hi,len(F)-1)+1,1 if hi<80 else 6):
        for s in range(0,len(F)-T,1 if hi<80 else 3):
            e=np.abs(G[s]-G[s+T]).mean()
            if calm:e+=max(0,speed[s:s+T].max()-calm)*.5+max(0,np.percentile(speed[s:s+T],80)-calm*.4)*.3
            if e<best[0]:best=(e,s,T)
    e,s,T=best;w=(np.arange(T)/T)[:,None];C=F[s:s+T]-w*(F[s+T]-F[s]) 
    return renorm(C),s,T,e
clips=[]
def add(name,f,walk,lo,hi,calm=None,span=None,once=False):
    F,v=feature(f'{IN}/{f}.bvh',walk,span)
    if once:C,s,T,e=F,0,len(F),0
    else:C,s,T,e=loop(F,v,lo,hi,calm)
    sp=float(v[s:s+T].mean()) if walk else 0;clips.append((name,C,sp,once));print(name,f,'start',s,'frames',T,'seam',round(e,4),'speed',round(sp,2))
add('walk0','07_01',True,28,40);add('walk1','08_01',True,24,40);add('walk2','08_04',True,28,50)
add('carry','70_01',True,28,50,None,(95,179))
add('idle0','40_10',False,120,240,.25);add('idle1','77_02',False,75,200,.25);add('talk','18_08',False,150,270,.2)
add('eat','79_12',False,90,240,.3);add('drink','79_38',False,75,130,.4);add('sweep','13_23',None,90,200,.6);add('reach','69_72',None,60,150,.8)
F,v=feature(f'{IN}/75_17.bvh',False);hy=F[:,1];down=int(np.argmax(hy<hy.min()+.03));print('seated from',down,'of',len(F),'until',len(F)-int(np.argmax(hy[::-1]<hy.min()+.03)))
clips.append(('sitdown',F[max(0,down-18):down+3],0,True));s=down+8;C=F[s:s+28];C=np.concatenate([C,C[::-1]]);clips.append(('sit',renorm(C),0,False))
# Swimming was recorded lying over a stool: the legs hung down, so they are lifted until the body lies level. The legs also stay nearer the middle.
def level(F,legs,arms,pitch):
    F=F.copy();F[:,:3]=0
    def tip(i,a):
        c,s=np.cos(a),np.sin(a);y,z=F[:,i+1].copy(),F[:,i+2].copy();F[:,i+1]=y*c-z*s;F[:,i+2]=y*s+z*c
    for side in(0,1):
        thigh=F[:,15+3*side:18+3*side].mean(0);shin=F[:,21+3*side:24+3*side].mean(0);a=np.arctan2(-(thigh+shin)[1],-(thigh+shin)[2]);off=legs-a
        for i in(15,21,39):tip(i+3*side,-off)
        for i in(27,33):tip(i+3*side,-arms)
    if legs>-.14:   # crawl: a small flutter from the hips, feet just under the surface
        for i,want,keep in((15,-.10,.85),(18,-.10,.85),(21,-.04,.5),(24,-.04,.5),(39,-.2,.4),(42,-.2,.4)):
            m=F[:,i:i+3].mean(0);w=np.array([m[0]*.6,np.sin(want),-np.cos(want)]);F[:,i:i+3]=w+(F[:,i:i+3]-m)*keep
    for i,b in enumerate(pitch):   # the back lies along the water, whatever the stool did
        q=F[:,3+4*i:7+4*i];X,Y,Z,W=q.T;up=np.array([(2*(X*Y-W*Z)).mean(),(1-2*(X*X+Z*Z)).mean(),(2*(Y*Z+W*X)).mean()]);a=np.arctan2(up[2],up[1])-0;d=(np.radians(b)-a)/2;c,s=np.cos(d),np.sin(d)
        F[:,3+4*i:7+4*i]=np.stack([c*X+s*W,c*Y-s*Z,c*Z+s*Y,c*W-s*X],1);print('  lay',i,round(np.degrees(a)),'->',b)
    return renorm(F)
for name,f,lo,hi,span,legs,arms,pitch in(('crawl','126_10',45,110,(140,310),-.12,.22,(84,80,70)),('breast','126_03',50,150,(60,640),-.16,.2,(80,72,48))):
    F,v=feature(f'{IN}/{f}.bvh','swim',span);C,s,T,e=loop(F,v,lo,hi);clips.append((name,level(C,legs,arms,pitch),0,False));print(name,f,'start',s,'frames',T,'seam',round(e,4))
import struct
b=b'MOVE'+struct.pack('<ii',len(clips),45)
for n,C,sp,once in clips:b+=struct.pack('<B',len(n))+n.encode()+struct.pack('<ifB',len(C),sp,once)
for n,C,sp,once in clips:b+=np.clip(np.round(C*8192),-32767,32767).astype('<i2').tobytes()
open(OUT,'wb').write(b);print(len(b)//1024,'KB')
from PIL import Image,ImageDraw
im=Image.new('RGB',(1500,150*len(clips)),'white');d=ImageDraw.Draw(im)
def fig(r,x,y):
    from math import cos,sin
    def pr(p):return(x+(p[2]*.85+p[0]*.5)*55,y-p[1]*55)
    def seg(a,v,l,c):b=a+v*l;d.line([pr(a),pr(b)],fill=c,width=3);return b
    def up(i,l):
        q=r[3+4*i:7+4*i];X,Y_,Z,W=q;return np.array([2*(X*Y_-W*Z),1-2*(X*X+Z*Z),2*(Y_*Z+W*X)])*l
    h=np.array([r[0],r[1],r[2]]);ch=h+up(0,.3)+up(1,.3);d.line([pr(h),pr(h+up(0,.3)),pr(ch)],fill='black',width=4);d.line([pr(ch),pr(ch+up(2,.3))],fill='green',width=5)
    L=lambda i:r[15+3*i:18+3*i]
    for k,c in((0,'red'),(1,'blue')):
        sd=np.array([-.1 if k==0 else .1,0,0]);a=seg(h+sd,L(k),.5,c);a=seg(a,L(2+k),.5,c);seg(a,L(8+k),.15,c);a=seg(ch+sd*1.8,L(4+k),.34,c);seg(a,L(6+k),.32,c)
for i,(n,C,sp,once) in enumerate(clips):
    d.text((4,150*i+4),n,fill='black')
    for k in range(12):fig(C[k*(len(C)-1)//11],90+k*118,150*i+135)
im.save(SHEET)
