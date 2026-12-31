# Apply planned edits directly into the original test methods (one version per method).
import sys, json, re
ROOT=sys.argv[1]
_src=open(sys.argv[0].rsplit('/',1)[0]+'/make_variants.py',encoding='utf-8').read()
D='StockDocumentServiceTest'; K='StocktakeServiceTest'; EXC='Exception.class'
exec(_src[_src.index('V=['):_src.index('\nsrc=')])
PLAN={'T02':'11','T19':'11','T22':'11','T25':'11',
      'T03':'10','T04':'10','T06':'10','T08':'10','T12':'10','T14':'10','T16':'10',
      'T01':'01','T09':'01','T10':'01','T15':'01','T18':'01','T21':'01','T24':'01',
      'T05':'00','T07':'00','T11':'00','T13':'00','T17':'00','T20':'00','T23':'00'}
base=ROOT+'/src/test/java/com/lekhoi/smart_warehouse/service/'
files={}
edits=[]  # (class, line0, kind, old, new)
key=[]
for vid,c,name,S,C in V:
    s,cc=PLAN[vid]
    key.append(dict(id=vid,test_class=c,method=name,expected_S=int(s),expected_C=int(cc),
        S_edit=dict(line=S[0],original=S[1],new=S[2]) if s=='1' else None,
        C_edit=dict(line=C[0],original=C[1],new='(deleted)') if cc=='1' else None))
    if s=='1': edits.append((c,S[0]-1,'S',S[1],S[2]))
    if cc=='1': edits.append((c,C[0]-1,'C',C[1],None))
for c in {e[0] for e in edits}:
    lines=open(base+c+'.java',encoding='utf-8',newline='').read().split('\n')
    # apply bottom-up so line numbers stay valid
    for cl,ln,kind,old,new in sorted([e for e in edits if e[0]==c],key=lambda e:-e[1]):
        assert lines[ln].count(old)==1,(c,ln,lines[ln])
        if kind=='S': lines[ln]=lines[ln].replace(old,new)
        else:
            rest=lines[ln].replace(old,'').rstrip()
            if rest.strip(): lines[ln]=rest
            else: del lines[ln]
    open(base+c+'.java','w',encoding='utf-8',newline='').write('\n'.join(lines))
json.dump(key,open(ROOT+'/dataset_plan.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
print('applied',len(edits),'edits to',len(key),'methods')
