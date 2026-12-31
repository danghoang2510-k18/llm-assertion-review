"""Rule-based assertion checker on the Java AST. Usage: python baseline.py <research dir> <test dir>
S=1 if any rule fires in the target method:
 R1 assertThrows/assertThrowsExactly with a generic type (Exception, RuntimeException, Throwable)
 R2 assertTrue/assertFalse whose condition contains <, >, <=, >= or !=
 R3 assertNotNull
 R4 verify(...) whose call arguments are all wildcard any() without a type, except verify(.., never())
C cannot be decided from assertion patterns; the reference point is the constant classifier C=1."""
import sys,json,csv,re
import javalang
from javalang import tree as T
R,TD=sys.argv[1:3]
GEN={'Exception','RuntimeException','Throwable'}
def never(inv): return any(isinstance(a,T.MethodInvocation) and a.member=='never' for a in inv.arguments)
def rules(m):
    f=set()
    for _,i in m.filter(T.MethodInvocation):
        if i.member in('assertThrows','assertThrowsExactly') and i.arguments and isinstance(i.arguments[0],T.ClassReference) and i.arguments[0].type.name in GEN: f.add('R1')
        if i.member in('assertTrue','assertFalse') and i.arguments:
            if any(b.operator in('<','>','<=','>=','!=') for _,b in i.arguments[0].filter(T.BinaryOperation)): f.add('R2')
        if i.member=='assertNotNull': f.add('R3')
        if i.member=='verify' and not never(i):
            for s in i.selectors or []:
                if isinstance(s,T.MethodInvocation) and s.arguments and all(isinstance(a,T.MethodInvocation) and a.member=='any' and not a.arguments for a in s.arguments): f.add('R4')
    return f
ms={}
for c in('StockDocumentServiceTest','StocktakeServiceTest'):
    for _,m in javalang.parse.parse(open(f'{TD}/{c}.java',encoding='utf-8').read()).filter(T.MethodDeclaration): ms[c,m.name]=m
key=json.load(open(R+'/dataset/dataset_answer_key.json',encoding='utf-8'));out=[]
for k in key:
    f=rules(ms[k['test_class'],k['method']]); out.append((k['id'],k['expected_S'],int(bool(f)),' '.join(sorted(f))))
tp=sum(a and b for _,a,b,_ in out);fp=sum((not a) and b for _,a,b,_ in out);fn=sum(a and not b for _,a,b,_ in out)
for o in out: print(*o)
print('S TP',tp,'FP',fp,'FN',fn,'P',tp/(tp+fp),'R',tp/(tp+fn),'F1',2*tp/(2*tp+fp+fn),'acc',(25-fp-fn)/25)
allm=[bool(rules(m)) for (c,n),m in ms.items() if n.startswith('function')]
print('all test methods in both files flagged',sum(allm),'/',len(allm))
csv.writer(open('baseline_labels.csv','w',newline='')).writerows([('ID','ref_S','rule_S','rules')]+out)
