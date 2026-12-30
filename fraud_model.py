"""Small explainable logistic model trained on synthetic review scenarios.
The output is a research review score, never a fraud probability or access decision.
"""
import math,random
FEATURES=("repeat_scan","text_mismatch","ocr_unreadable")
def sigmoid(z):return 1/(1+math.exp(-max(-40,min(40,z))))
def train(seed=42,n=1600):
    rng=random.Random(seed)
    rows=[]
    for _ in range(n):
        flags=[float(rng.random()<p) for p in (.25,.30,.19)]
        p=sigmoid(-2.5+2.4*flags[0]+3.0*flags[1]+1.4*flags[2])
        rows.append((flags,int(rng.random()<p)))
    split=int(n*.8);w=[0.]*4
    for _ in range(650):
        grad=[0.]*4
        for x,y in rows[:split]:
            v=[1.,*x];d=sigmoid(sum(a*b for a,b in zip(w,v)))-y
            for i in range(4):grad[i]+=d*v[i]
        for i in range(4):w[i]-=.55*grad[i]/split
    held=rows[split:]
    acc=sum((sigmoid(sum(a*b for a,b in zip(w,[1.,*x])))>=.5)==bool(y) for x,y in held)/len(held)
    return w,{"training_rows":split,"holdout_rows":len(held),"synthetic_holdout_accuracy":round(acc,4),"seed":seed}
WEIGHTS,METRICS=train()
def review_score(repeat_scan:bool,text_mismatch:bool,ocr_unreadable:bool):
    flags=[repeat_scan,text_mismatch,ocr_unreadable]
    score=round(100*sigmoid(sum(a*b for a,b in zip(WEIGHTS,[1.,*map(float,flags)]))))
    return {"review_score":score,"signals":[f for f,v in zip(FEATURES,flags) if v],"recommendation":"manual_review" if any(flags) else "no_flag_detected","model_scope":"synthetic training only; not a calibrated real-world fraud probability"}
