import xml.etree.ElementTree as ET, re, json, collections, sys
def load(p):
    r=ET.parse(p).getroot(); kill=collections.defaultdict(set); desc={}
    cnt=collections.Counter()
    for m in r:
        base=(m.findtext('mutatedClass'),m.findtext('mutatedMethod'),m.findtext('lineNumber'),m.findtext('mutator'),m.findtext('description'))
        cnt[base]+=1; k=base+(cnt[base],)
        desc[k]=f"{base[0].split('.')[-1]}.{base[1]}:{base[2]} {base[3].split('.')[-1]} – {base[4]}"
        t=m.findtext('killingTests')
        for x in (t.split('|') if t else []):
            mm=re.search(r'method:([^()\]]+)',x)
            if mm: kill[mm.group(1)].add(k)
    return kill,desc
ok,desc=load(sys.argv[1]); nk,_=load(sys.argv[2])
plan=json.load(open(sys.argv[3],encoding='utf-8'))
bad=0
for p in plan:
    m=p['method']; lost=ok[m]-nk[m]; gained=nk[m]-ok[m]
    exp_any=p['expected_S'] or p['expected_C']
    good=(len(lost)>0) if exp_any else (len(lost)==0 and len(gained)==0)
    bad+=not good
    p['killed_original']=len(ok[m]); p['killed_edited']=len(nk[m])
    p['mutants_now_surviving']=sorted(desc[k] for k in lost)
    p['pitest_confirms']=good
    print(f"{p['id']} S={p['expected_S']} C={p['expected_C']} orig={len(ok[m]):3d} edited={len(nk[m]):3d} lost={len(lost):2d} {'OK' if good else 'CHECK'}")
print('not confirmed:',bad)
json.dump(plan,open(sys.argv[4],'w',encoding='utf-8'),ensure_ascii=False,indent=1)
