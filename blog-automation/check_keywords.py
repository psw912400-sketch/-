import subprocess,json,re,html,urllib.parse as U
from concurrent.futures import ThreadPoolExecutor as X
def get(u): return subprocess.run(["curl","-sS","-m","15","-A","Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/130 Safari/537.36",u],capture_output=True).stdout.decode("utf8","ignore")
A=["의왕 에어컨","의왕 시스템에어컨","의왕 냉난방기","의왕 에어컨청소","명동 에어컨","명동 시스템에어컨","중구 에어컨청소","시스템에어컨 청소","냉난방기 청소","사무실 에어컨","매장 에어컨","스마트시티 퀀텀"]
def ac(q):
    try: return q,[i[0] for g in json.loads(get("https://ac.search.naver.com/nx/ac?con=1&frm=nv&ans=2&r_format=json&r_enc=UTF-8&r_unicode=0&t_koreng=1&run=2&rev=4&q_enc=UTF-8&st=100&q="+U.quote(q)))["items"] for i in g][:10]
    except Exception as e: return q,repr(e)
S=["의왕 에어컨 청소","의왕 시스템에어컨 청소","의왕 냉난방기 청소","명동 에어컨 청소","명동 시스템에어컨 청소","서울 중구 에어컨 청소"]
def bl(q):
    h=get("https://search.naver.com/search.naver?ssc=tab.blog.all&query="+U.quote(q)); out=[]; seen=set()
    for m in re.finditer(r'<a[^>]+href="https://blog\.naver\.com/([\w-]+)/(\d+)[^"]*"[^>]*>([\s\S]*?)</a>',h):
        t=html.unescape(re.sub("<[^>]+>","",m[3])).strip()
        if len(t)>8 and m[2] not in seen: seen.add(m[2]); out.append((m[1],t[:75]))
    return q,len(h),out[:10]
with X(4) as e:
    for q,r in e.map(ac,A): print("AC",q,"→",r)
    for q,n,o in e.map(bl,S):
        print("\n##",q,n)
        for i,(a,t) in enumerate(o,1): print(i,a,"|",t)
