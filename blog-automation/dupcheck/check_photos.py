import glob,os,json,sys,numpy as np
from PIL import Image
from index_photos import sig
A=json.load(open('all.json'));Z=[np.load(f'ix{m}.npz') for m in(0,1,2)];K=np.concatenate([z['k'] for z in Z]);V=np.concatenate([z['v'] for z in Z])
det='-d' in sys.argv;W=[a for a in sys.argv[1:] if a!='-d'] or [os.path.basename(d) for d in sorted(glob.glob('c/*'))]
print(len(K),'imgs',len(set(K)),'posts')
for w in W:
    F=sorted(glob.glob(f'c/{w}/*.jpg') if '/' not in w else glob.glob(w),key=lambda p:p.zfill(80));h={};n=0;o=[]
    for f in F:
        s=V@sig(Image.open(f));i=int(s.argmax())
        if s[i]>.95:n+=1;h[K[i]]=h.get(K[i],0)+1;o.append(os.path.basename(f)[:-4])
    print(w,f'{n}/{len(F)}',[(k[:4],k[-12:],A[k][0][:30],c) for k,c in sorted(h.items(),key=lambda x:-x[1])[:3]],('used:'+','.join(o)) if det else '')
