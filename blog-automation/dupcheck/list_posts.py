import urllib.request,json
from concurrent.futures import ThreadPoolExecutor as T
def g(a):
    b,p=a
    try:
        d=json.loads(urllib.request.urlopen(urllib.request.Request(f'https://m.blog.naver.com/api/blogs/{b}/post-list?categoryNo=0&itemCount=24&page={p}',headers={'User-Agent':'Mozilla/5.0 (iPhone)','Referer':f'https://m.blog.naver.com/{b}'}),timeout=15).read());return b,d['result']['items']
    except Exception as e:return b,[]
o={}
with T(8) as p:
    for b,L in p.map(g,[(b,i) for b in('psw2322','pink123bird') for i in range(1,41)]):
        for x in L:o[f"{b}/{x['logNo']}"]=[x.get('titleWithInspectMessage') or x.get('title'),x.get('addDate')]
json.dump(o,open('all.json','w'),ensure_ascii=False)
import collections,datetime
print(len(o),collections.Counter((k.split('/')[0],datetime.datetime.fromtimestamp(v[1]/1000).year) for k,v in o.items() if v[1]))
