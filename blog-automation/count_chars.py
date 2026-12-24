import sys,re
for f in sys.argv[1:]:
    s=open(f,encoding="utf8").read(); s=re.sub(r"(?m)^\[.*\]\n?","",s); s=re.sub(r"\*\*|==|■ ","",s); s=re.sub(r"\n{3,}","\n\n",s).strip()
    print(f[-9:],"줄바꿈 포함",len(s),"| 띄어쓰기 포함",len(s.replace("\n","")),"| 공백 제외",len(re.sub(r"\s","",s)))
