import json,re,sys,glob,collections,csv
R=sys.argv[1]
key={k['id']:k for k in json.load(open(R+'/dataset/dataset_answer_key.json',encoding='utf-8'))}
lab={r['run_id']:r for r in csv.DictReader(open(R+'/outputs/labels_vs_answer_key.csv',encoding='utf-8-sig'))}
norm=lambda s:re.sub(r'\s+','',s)
Q=collections.defaultdict(lambda:[0,0]);L=collections.defaultdict(lambda:[0,0]);G=collections.defaultdict(lambda:[0,0]);bad=[];miss=[]
cdel={}
for f in sorted(glob.glob(R+'/outputs/by-run/*/*/*.txt')):
    run=re.search(r'(ChatGPT|Gemini)_(T\d\d)_(P\d)\.txt',f);m,t,p=run.groups();cfg=m+' '+p
    inp=open(f'{R}/inputs/REVIEW_INPUT_{t}.txt',encoding='utf-8').read();o=open(f,encoding='utf-8').read()
    nums=collections.defaultdict(set)
    for n,c in re.findall(r'^ *(\d+) \| ?(.*)$',inp,re.M): nums[int(n)].add(norm(c))
    # numbered code lines quoted in the output
    for n,c in re.findall(r'^ *(\d+) \| ?(.*)$',o,re.M):
        if not norm(c) or norm(c) in('...','…'):continue
        ok=norm(c) in nums[int(n)] or any(norm(c) and norm(c) in x for x in nums[int(n)]);Q[cfg][0]+=ok;Q[cfg][1]+=1
        if not ok: bad.append((cfg,t,n,c.strip()[:70]))
    # location of the seeded specificity edit
    k=key[t]
    if k['S_edit']:
        a,b=map(int,re.search(r'lines (\d+)–(\d+)',inp).groups())
        new=norm(k['S_edit']['new']);new='assertThrows(Exception.class' if new=='Exception.class' else new
        line=[n for n in range(a,b+1) if any(new in x for x in nums[n])]
        if not line: line=[n for n in range(a,b+1) if any(('assertThrows(Exception.class' in x) or 'save(any())' in x and 'verify' in x for x in nums[n])]
        assert line,(t,new)
        if lab[f'{m}_{p}_{t}']['S']=='1':
            sec=o[o.index('C. FINDINGS'):] if 'C. FINDINGS' in o else o
            fnd=re.split(r'\n\s*(?:Finding ID|F\d+\s*\n)',sec);fnd=[x for x in fnd if re.search(r'Specificity',x[:600])]
            txt=' '.join(fnd)
            loc=re.findall(r'(?:lines?|java:)\s*(\d+)(?:\s*[–\-—]\s*(\d+))?',txt)
            hit=any(int(x)<=line[0]<=int(y or x) for x,y in loc)
            code=new in norm(txt) or 'assertThrows(Exception.class' in norm(txt) and 'Exception.class' in k['S_edit']['new']
            G[cfg][0]+=hit or code;G[cfg][1]+=1;L[cfg][0]+=hit;L[cfg][1]+=1
            if not hit: miss.append((cfg,t,line,loc[:5],code))
print('quoted numbered lines ok/total',dict(Q));print('bad',len(bad),bad[:25])
print('S edit line cited',dict(L));print('S edit cited by line or code',dict(G));print(miss)
