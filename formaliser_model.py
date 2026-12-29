"""Formaliser's Gauntlet instance FG-A5AAFDF6FA. Solve with scipy.optimize.milp (HiGHS)."""
import json
import numpy as np
from scipy.optimize import milp, Bounds, LinearConstraint
jobs = [f'J{i}' for i in range(1,19)]
lines = [f'M{i}' for i in range(1,7)]
costs = [[8,2,8,8,7,12],[10,8,3,9,8,13],[11,12,3,8,13,7],[13,13,7,7,8,1],[10,7,8,13,1,7],[10,12,11,11,1,12],[7,11,9,9,1,12],[8,11,8,3,10,11],[9,8,11,10,12,2],[9,1,7,13,12,9],[2,9,13,13,1,11],[3,13,8,10,8,7],[9,1,9,8,13,10],[10,12,7,1,7,7],[13,12,8,13,10,2],[9,10,2,12,7,8],[12,11,7,9,1,9],[1,9,13,8,9,13]]
eligible = [[2,4,6],[3,4],[1,2,3],[1,3,5,6],[1,3,5],[1,2,5,6],[2,5],[4,6],[2,6],[1,2,4,5],[1,2,5,6],[1,2,3,6],[1,2,4],[4,6],[2,5,6],[1,3],[1,3,5],[1,3]]
# Section G waives the provisional restriction on J5/M5.
separations = [[12,2],[13,2],[1,14],[16,6],[1,3]]
precedence = [[12,15],[7,9],[12,5],[12,3]]
n=108
rows, lower, upper = [], [], []
def constrain(terms, lo, hi):
    row=np.zeros(n)
    for j,m,c in terms: row[(j-1)*6+m-1]+=c
    rows.append(row); lower.append(lo); upper.append(hi)
for j in range(1,19): constrain([(j,m,1) for m in range(1,7)],1,1)
for m in range(1,7): constrain([(j,m,1) for j in range(1,19)],3 if m==1 else 0,3 if m==1 else 4)
for a,b in separations:
    for m in range(1,7): constrain([(a,m,1),(b,m,1)],0,1)
for a,b in precedence:
    constrain([(a,m,m) for m in range(1,7)]+[(b,m,-m) for m in range(1,7)],-np.inf,-1)
ub=np.array([int(m in eligible[j-1]) for j in range(1,19) for m in range(1,7)])
result=milp(np.array(costs).flatten(),integrality=np.ones(n),bounds=Bounds(np.zeros(n),ub),constraints=LinearConstraint(np.array(rows),lower,upper))
assert result.success, result.message
x=np.rint(result.x).reshape(18,6).astype(int)
print(json.dumps({'assignment':{j:lines[int(v.argmax())] for j,v in zip(jobs,x)},'objective':int(round(result.fun))},indent=2))
