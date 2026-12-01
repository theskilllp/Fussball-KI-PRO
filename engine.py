import math
from collections import defaultdict

def predict(matches,home,away):
    ratings=defaultdict(lambda:1500.)
    goals=defaultdict(list)
    for h,a,x,y in matches:
        d=ratings[h]-ratings[a]+65
        e=1/(1+10**(-d/400)); s=1 if x>y else .5 if x==y else 0
        change=24*(s-e); ratings[h]+=change; ratings[a]-=change
        goals[h].append((x,y)); goals[a].append((y,x))
    if min(len(goals[home]),len(goals[away]))<5: return []
    def avg(t,i):
        g=goals[t][-20:]; return (sum(v[i] for v in g)+7)/(len(g)+5)
    diff=(ratings[home]-ratings[away])/800
    x=max(.2,min(5,(avg(home,0)+avg(away,1))/2*math.exp(diff+.12)))
    y=max(.2,min(5,(avg(away,0)+avg(home,1))/2*math.exp(-diff-.12)))
    p=[(i,j,math.exp(-x-y)*x**i*y**j/math.factorial(i)/math.factorial(j)) for i in range(16) for j in range(16)]
    z=sum(v for _,_,v in p)
    return sorted([(i,j,v/z) for i,j,v in p],key=lambda t:-t[2])
