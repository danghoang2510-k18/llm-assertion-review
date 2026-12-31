import xml.etree.ElementTree as ET, re, json, collections, csv, sys
r=ET.parse('build/reports/pitest/mutations.xml').getroot()
kill=collections.defaultdict(set); cov=collections.defaultdict(set)
desc={}
for i,m in enumerate(r):
    desc[i]=f"{m.findtext('mutatedClass').split('.')[-1]}:{m.findtext('lineNumber')} {m.findtext('mutator').split('.')[-1]} – {m.findtext('description')}"
    for tag,dst in (('killingTests',kill),('succeedingTests',None)):
        t=m.findtext(tag)
        if not t: continue
        for x in t.split('|'):
            mm=re.search(r'method:([^()\]]+)',x)
            if mm:
                cov[mm.group(1)].add(i)
                if dst is not None: dst[mm.group(1)].add(i)
key=json.load(open('answer_key.json',encoding='utf-8'))
kept=0
for k in key:
    o,v=k['original_method'],k['variant_method']
    lost=sorted(kill[o]-kill[v]); gained=sorted(kill[v]-kill[o])
    k['killed_original']=len(kill[o]); k['killed_variant']=len(kill[v])
    k['mutants_now_surviving']=[desc[i] for i in lost]
    k['valid']=len(lost)>0
    kept+=k['valid']
    print(f"{k['variant_id']:7s} orig={len(kill[o]):2d} var={len(kill[v]):2d} lost={len(lost):2d} gained={len(gained)} {'KEEP' if k['valid'] else 'drop'}")
print('kept',kept,'/',len(key))
json.dump(key,open('answer_key_validated.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
