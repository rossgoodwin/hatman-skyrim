import os,sys;HM=os.environ.get("HATMAN_ROOT") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
"""Rebuild the posed figure from the finished .nif only."""
import numpy as np,subprocess,os
from scipy.spatial.transform import Rotation as Ro,Slerp
def load(nif):
    t='/tmp/%s.txt'%os.path.basename(nif);subprocess.run([HM+'/build/n2t',nif,t],stderr=subprocess.DEVNULL,check=True);L=open(t).read().split('\n');nodes={};keys={};sh=[];i=0
    while i<len(L):
        l=L[i];i+=1
        if l.startswith('N|'):_,n,p,t=l.split('|');nodes[n]=(p,np.array(t.split(),float))
        elif l.startswith('K|'):
            _,n,T,q,tr=l.split('|');q=np.array(q.split(),float).reshape(-1,5);tr=np.array(tr.split(),float).reshape(-1,4);keys[n]=(float(T),q,tr)
        elif l.startswith('S|'):
            _,n,p,nv,nt,b,tx=l.split('|');nv,nt=int(nv),int(nt);V=np.array([x.split() for x in L[i:i+nv]],float);i+=nv;F=np.array([x.split() for x in L[i:i+nt]],int);i+=nt;b=[x for x in b.split(';') if x];s=dict(name=n,parent=p,V=V,F=F,bones=b,tex=tx)
            if b: s['s2b']=np.array(L[i].split(),float).reshape(-1,3);i+=2;s['W']=np.array([x.split() for x in L[i:i+nv]],float);i+=nv
            sh.append(s)
    return nodes,keys,sh
def pose_nif(nodes,keys,sh,t):
    G={}
    def g(n):
        if n in G:return G[n]
        p,tr=nodes[n];R=np.eye(3)
        if n in keys:
            T,q,k=keys[n];tt=t%T;R=Slerp(q[:,0],Ro.from_quat(q[:,[2,3,4,1]]))(tt).as_matrix()
            if len(k):tr=np.array([np.interp(tt,k[:,0],k[:,j]) for j in(1,2,3)])
        if p: a=g(p);G[n]=(a[0]@R,a[1]+a[0]@tr)
        else:G[n]=(R,tr)
        return G[n]
    out=[]
    for s in sh:
        P,N=s['V'][:,:3],s['V'][:,3:6]
        if s['bones']:
            o=np.zeros_like(P);on=np.zeros_like(P)
            for j in range(4):
                w=s['W'][:,2*j];bi=s['W'][:,2*j+1].astype(int)
                for b in np.unique(bi):
                    k=bi==b;r,tt=g(s['bones'][b]);o[k]+=w[k,None]*((P[k]+s['s2b'][b])@r.T+tt);on[k]+=w[k,None]*(N[k]@r.T)
        else: r,tt=g(s['parent']);o=P@r.T+tt;on=N@r.T
        out.append((s['name'],o,on,s['V'][:,6:8],s['F'],s['tex']))
    return out
