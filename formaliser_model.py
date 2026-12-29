"""FG-A5AAFDF6FA: Z3 Optimize model for the night-shift assignment."""
import json
from z3 import Int, Or, Sum, If, Optimize, sat
jobs = [f"J{i}" for i in range(1,19)]
lines = [f"M{i}" for i in range(1,7)]
costs = [[8,2,8,8,7,12],[10,8,3,9,8,13],[11,12,3,8,13,7],[13,13,7,7,8,1],[10,7,8,13,1,7],[10,12,11,11,1,12],[7,11,9,9,1,12],[8,11,8,3,10,11],[9,8,11,10,12,2],[9,1,7,13,12,9],[2,9,13,13,1,11],[3,13,8,10,8,7],[9,1,9,8,13,10],[10,12,7,1,7,7],[13,12,8,13,10,2],[9,10,2,12,7,8],[12,11,7,9,1,9],[1,9,13,8,9,13]]
eligible = [[2,4,6],[3,4],[1,2,3],[1,3,5,6],[1,3,5],[1,2,5,6],[2,5],[4,6],[2,6],[1,2,4,5],[1,2,5,6],[1,2,3,6],[1,2,4],[4,6],[2,5,6],[1,3],[1,3,5],[1,3]]
separations = [(12,2),(13,2),(1,14),(16,6),(1,3)]
precedence = [(12,15),(7,9),(12,5),(12,3)]
# Section G waives F, so J5 is eligible for M5.
s = Optimize()
line = {i:Int(f"line_J{i}") for i in range(1,19)}
for i in range(1,19):
    s.add(Or([line[i]==m for m in eligible[i-1]]))
for m in range(1,7):
    count = Sum([If(line[i]==m,1,0) for i in range(1,19)])
    s.add(count==3 if m==1 else count<=4)
for a,b in separations: s.add(line[a]!=line[b])
for a,b in precedence: s.add(line[a]<line[b])
total = Sum([If(line[i]==m,costs[i-1][m-1],0) for i in range(1,19) for m in range(1,7)])
s.minimize(total)
assert s.check()==sat
model=s.model()
print(json.dumps({"assignment":{jobs[i-1]:lines[model.eval(line[i]).as_long()-1] for i in range(1,19)},"objective":model.eval(total).as_long()}, indent=2))
