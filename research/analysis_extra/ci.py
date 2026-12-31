import csv,sys,random,math,collections
R=sys.argv[1];rows=list(csv.DictReader(open(R+'/outputs/labels_vs_answer_key.csv',encoding='utf-8-sig')))
def wil(k,n,z=1.959964):
    p=k/n;d=1+z*z/n;c=(p+z*z/2/n)/d;h=z*math.sqrt(p*(1-p)/n+z*z/4/n/n)/d;return c-h,c+h
def f1(x):
    tp=sum(e=='1' and v=='1' for e,v in x);fp=sum(e=='0' and v=='1' for e,v in x);fn=sum(e=='1' and v!='1' for e,v in x);return 2*tp/(2*tp+fp+fn) if tp else 0
rnd=random.Random(20261229)
for d in 'SC':
  for m in('ChatGPT','Gemini'):
    for p in('P1','P2'):
      x=[(r['exp_'+d],r[d]) for r in rows if r['model']==m and r['prompt']==p];assert len(x)==25
      pos=[a for a in x if a[0]=='1'];neg=[a for a in x if a[0]=='0']
      acc=sum(a==b for a,b in x);tp=sum(b=='1' for a,b in pos);fp=sum(b=='1' for a,b in neg)
      bs=sorted(f1(rnd.choices(pos,k=11)+rnd.choices(neg,k=14)) for _ in range(10000))
      F=lambda t:'%.2f-%.2f'%t
      print(d,m,p,'acc',acc,F(wil(acc,25)),'prec',f'{tp}/{tp+fp}',F(wil(tp,tp+fp)),'rec',f'{tp}/11',F(wil(tp,11)),'F1 %.3f'%f1(x),F((bs[250],bs[9749])))
print('rule S acc',wil(25,25),'rec',wil(11,11));x=[('1','1')]*11+[('0','1')]*14;print('always-1 C F1',f1(x),'acc',11/25)
