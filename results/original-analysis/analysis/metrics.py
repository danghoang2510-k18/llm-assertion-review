import csv, itertools, math, json
from collections import Counter
rows=list(csv.DictReader(open('labels_vs_answer_key.csv')))
M=['ChatGPT','Gemini'];P=['P1','P2'];CR=['S','C']
def get(m,p): return {r['test_id']:r for r in rows if r['model']==m and r['prompt']==p}
def prf(pairs):  # pairs (gold,pred) with pred in 0/1
    tp=sum(g=='1' and y=='1' for g,y in pairs); fp=sum(g=='0' and y=='1' for g,y in pairs)
    fn=sum(g=='1' and y=='0' for g,y in pairs); tn=sum(g=='0' and y=='0' for g,y in pairs)
    pr=tp/(tp+fp) if tp+fp else float('nan'); rc=tp/(tp+fn) if tp+fn else float('nan')
    f1=2*pr*rc/(pr+rc) if pr+rc and not math.isnan(pr+rc) else 0.0
    acc=(tp+tn)/len(pairs) if pairs else float('nan')
    # F1 for class 0 for macro
    p0=tn/(tn+fn) if tn+fn else float('nan'); r0=tn/(tn+fp) if tn+fp else float('nan')
    f0=2*p0*r0/(p0+r0) if p0+r0 and not math.isnan(p0+r0) else 0.0
    return dict(TP=tp,FP=fp,FN=fn,TN=tn,acc=acc,P=pr,R=rc,F1=f1,macroF1=(f1+f0)/2,n=len(pairs))
def strict(pairs):  # U counts as wrong: gold1&U -> FN ; gold0&U -> FP-like error? use "wrong" for acc; for PRF: U on gold1 = FN, U on gold0 = not flagged (no FP)
    tp=sum(g=='1' and y=='1' for g,y in pairs); fp=sum(g=='0' and y=='1' for g,y in pairs)
    fn=sum(g=='1' and y!='1' for g,y in pairs); tn=sum(g=='0' and y=='0' for g,y in pairs)
    pr=tp/(tp+fp) if tp+fp else float('nan'); rc=tp/(tp+fn)
    f1=2*pr*rc/(pr+rc) if pr+rc else 0.0
    acc=(tp+tn)/len(pairs)
    return dict(TP=tp,FP=fp,FN=fn,TN=tn,acc=acc,P=pr,R=rc,F1=f1,n=len(pairs))
res=[]
for m in M:
  for p in P:
    d=get(m,p)
    for c in CR:
      pairs=[(d[t]['exp_'+c],d[t][c]) for t in sorted(d)]
      u=sum(y=='U' for _,y in pairs)
      for mode in ['A_strict','B_exclude','C_U_as_1','D_U_as_0']:
        if mode=='A_strict': r=strict(pairs)
        elif mode=='B_exclude': r=prf([x for x in pairs if x[1]!='U'])
        elif mode=='C_U_as_1': r=prf([(g,'1' if y=='U' else y) for g,y in pairs])
        else: r=prf([(g,'0' if y=='U' else y) for g,y in pairs])
        r.update(model=m,prompt=p,crit=c,mode=mode,U=u,coverage=(25-u)/25); res.append(r)
keys=['model','prompt','crit','mode','n','U','coverage','TP','FP','FN','TN','acc','P','R','F1','macroF1']
with open('analysis/metrics_all.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=keys,extrasaction='ignore');w.writeheader()
    for r in res: w.writerow({k:(round(v,3) if isinstance(v,float) else v) for k,v in r.items()})
def kappa(a,b,cats=('0','1','U')):
    n=len(a);po=sum(x==y for x,y in zip(a,b))/n
    ca,cb=Counter(a),Counter(b);pe=sum(ca[k]*cb[k] for k in cats)/n/n
    return po,(po-pe)/(1-pe) if pe<1 else float('nan')
agree=[]
T=sorted(get('ChatGPT','P1'))
for c in CR:
  for p in P:
    a=[get('ChatGPT',p)[t][c] for t in T]; b=[get('Gemini',p)[t][c] for t in T]
    po,k=kappa(a,b); agree.append(('ChatGPT vs Gemini',p,c,po,k))
  for m in M:
    a=[get(m,'P1')[t][c] for t in T]; b=[get(m,'P2')[t][c] for t in T]
    po,k=kappa(a,b); agree.append((m+' P1 vs P2','-',c,po,k))
with open('analysis/agreement.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['pair','prompt','crit','percent_agreement','cohen_kappa_3class'])
    for x in agree: w.writerow([x[0],x[1],x[2],round(x[3],3),round(x[4],3)])
# both-correct agreement & joint correctness + McNemar exact P1 vs P2 (strict correctness)
def mcnemar(b,c):
    n=b+c
    if n==0: return 1.0
    k=min(b,c); p=sum(math.comb(n,i) for i in range(k+1))/2**n*2
    return min(1.0,p)
mc=[]
for m in M:
  for c in CR+['both']:
    g1,g2=get(m,'P1'),get(m,'P2')
    f=lambda r:(r['S_match']=='1' and r['C_match']=='1') if c=='both' else r[c+'_match']=='1'
    b=sum(f(g1[t]) and not f(g2[t]) for t in T); cc=sum(not f(g1[t]) and f(g2[t]) for t in T)
    mc.append((m,c,b,cc,mcnemar(b,cc)))
# model vs model correctness McNemar per prompt
for p in P:
  for c in CR+['both']:
    g1,g2=get('ChatGPT',p),get('Gemini',p)
    f=lambda r:(r['S_match']=='1' and r['C_match']=='1') if c=='both' else r[c+'_match']=='1'
    b=sum(f(g1[t]) and not f(g2[t]) for t in T); cc=sum(not f(g1[t]) and f(g2[t]) for t in T)
    mc.append(('ChatGPT vs Gemini '+p,c,b,cc,mcnemar(b,cc)))
with open('analysis/mcnemar.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(['comparison','crit','only_first_correct','only_second_correct','exact_p'])
    for x in mc: w.writerow([x[0],x[1],x[2],x[3],round(x[4],3)])
# confusion 3-class per condition & by quadrant
quad=[]
for m in M:
  for p in P:
    d=get(m,p)
    for c in CR:
      cm=Counter((d[t]['exp_'+c],d[t][c]) for t in T)
      quad.append((m,p,c,{f'{g}->{y}':cm[(g,y)] for g in '01' for y in '01U'}))
    q=Counter()
    for t in T:
      key=d[t]['exp_S']+d[t]['exp_C']; q[(key,'both' if d[t]['both_match']=='1' else 'miss')]+=1
    quad.append((m,p,'quadrant',{k:q[(k,'both')] for k in ['11','10','01','00']}))
json.dump(quad,open('analysis/confusion.json','w'),indent=1)
# exact match / joint
for m in M:
  for p in P:
    d=get(m,p);print(m,p,'joint',sum(d[t]['both_match']=='1' for t in T))
