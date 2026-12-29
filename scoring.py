"""Agent Skillbook scoring v1. Run with Python 3.10+ and a result JSON on stdin."""
from math import isqrt

def distance(a,b):
    return isqrt(sum((i-j)**2 for i,j in zip(a,b)))


def restore(items, order, delay):
    ready=[0,delay]
    loss=0
    rows=[]
    for i in order:
        d=items[i]
        lane=int(ready[1]<ready[0])
        start=ready[lane]
        ready[lane]+=d['minutes']
        penalty=d['priority']*max(0,ready[lane]-d['reserve'])
        loss+=penalty
        rows.append(dict(name=d['name'],crew='AB'[lane],start=start,finish=ready[lane],loss=penalty))
    return dict(delay=delay,loss=loss,finish=max(ready),rows=rows)


def judge(game, items, order):
    if (type(order) is not list or len(order)!=len(items)
            or any(type(x) is not int for x in order)
            or sorted(order)!=list(range(len(items)))):
        raise ValueError('Send every zero-based index exactly once.')
    if game=='blackout':
        cases=[restore(items,order,d) for d in (0,12)]
        return 10000-sum(case['loss'] for case in cases), [
            f"Delay {case['delay']} · {r['name']} · crew {r['crew']} · minute {r['finish']} · loss {r['loss']}"
            for case in cases for r in case['rows']]
    steps = []
    pos, score, load, lanes = [50,50], 0, 0, [0,0,0]
    for i in order:
        item = items[i]
        if game == 'circuit':
            cost = distance(pos,item)
            score += cost
            pos = item
            steps.append(f'Beacon {i} · +{cost} distance')
        elif game == 'cargo':
            if load+item[0] <= 100:
                load += item[0]
                score += item[1]
                steps.append(f'Load {i} · {load}/100 · +{item[1]}')
            else:
                steps.append(f'Skip {i} · no space')
        else:
            lane = lanes.index(min(lanes))
            lanes[lane] += item
            steps.append(f'Job {i} → lane {lane+1} · finishes at {lanes[lane]}')
    if game == 'circuit':
        cost = distance(pos,[50,50])
        score = 2000-score-cost
        steps.append(f'Base · +{cost} distance')
    if game == 'relay':
        score = 1000-max(lanes)
    return score, steps



if __name__ == '__main__':
    import json, sys
    r=json.load(sys.stdin)
    points,_=judge(r['game'],r['items'],r['order'])
    print('Recomputed',points,'published',r['score'])
    sys.exit(0 if points==r['score'] else 1)
