import sys,json,re,io,urllib.request,datetime,numpy as np
from concurrent.futures import ThreadPoolExecutor as T
from PIL import Image
def g(u):
    for _ in range(2):
        try:return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0 (iPhone)','Referer':'https://m.blog.naver.com/'}),timeout=15).read()
        except Exception:pass
    return b''
def sig(im):
    im=im.convert('L');w,h=im.size;s=min(w,h*4/3);v=np.asarray(im.crop((int((w-s)/2),0,int((w+s)/2),h)).resize((16,12),Image.BOX),float).ravel();v-=v.mean();return v/(np.linalg.norm(v) or 1)
if __name__=='__main__':
    m=int(sys.argv[1]);A=json.load(open('all.json'));K=sorted(k for k,v in A.items() if v[1] and datetime.datetime.fromtimestamp(v[1]/1000).year>=2023)[m::3]
    def P(k):
        t=g('https://m.blog.naver.com/'+k).decode('utf8','ignore');return k,list(dict.fromkeys(re.findall(r'https://mblogthumb-phinf\.pstatic\.net/[^"?\s\\]+',t)))[:45]
    def D(a):
        try:return a[0],sig(Image.open(io.BytesIO(g(a[1]+'?type=w400'))))
        except Exception:return a[0],None
    ks=[];vs=[]
    with T(12) as p:
        for i in range(0,len(K),20):
            I=[(k,u) for k,L in p.map(P,K[i:i+20]) for u in L]
            for k,s in p.map(D,I):
                if s is not None:ks.append(k);vs.append(s)
            np.savez(f'ix{m}.npz',k=np.array(ks),v=np.array(vs));print(m,i+20,len(K),len(ks),flush=True)
