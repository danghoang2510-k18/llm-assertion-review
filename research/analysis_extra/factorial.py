import xml.etree.ElementTree as ET,re,json,collections,sys
R=sys.argv[1]
def load(p):
    k=collections.defaultdict(set);cnt=collections.Counter()
    for m in ET.parse(p).getroot():
        b=tuple(m.findtext(x) for x in('mutatedClass','mutatedMethod','methodDescription','lineNumber','mutator','description'));cnt[b]+=1
        for x in (m.findtext('killingTests') or '').split('|'):
            mm=re.search(r'method:([^()\]]+)',x)
            if mm:k[mm[1]].add(b+(cnt[b],))
    return k
v=load(R+'/pitest-variants-ALL/mutations.xml');d=load(R+'/pitest-dataset-ALL/mutations.xml')
key={x['id']:x for x in json.load(open(R+'/dataset/dataset_answer_key.json',encoding='utf-8'))}
var={x['variant_id']:x for x in json.load(open(R+'/answer_key_validated.json',encoding='utf-8'))}
for t in('T02','T19','T22','T25'):
    m=key[t]['method'];o=v[m]
    s=o-v[var[t+'_S']['variant_method']];c=o-v[var[t+'_C']['variant_method']];b=o-d[m]
    print(t,'V00',len(o),'V10',len(o-s),'V01',len(o-c),'V11',len(d[m]),'| lostS',len(s),'lostC',len(c),'both',len(s&c),'lost11',len(b),'extra(interaction)',len(b-(s|c)),'missing',len((s|c)-b))
    assert var[t+'_S']['original_statement']==key[t]['S_edit']['original'] and var[t+'_C']['original_statement']==key[t]['C_edit']['original'],t
