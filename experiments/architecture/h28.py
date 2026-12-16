"""Second direct pair. Only the starter and visible tests enter real workspaces."""

BRIEF = "Audit synthetic service availability and attribute downtime without double counting."
CONTRACT = [
    "S1. Implement audit(start, end, shifts, pauses, incidents) in duration.py. All times are integer minutes and intervals are half-open. Lists may be empty or unsorted. Do not mutate inputs.",
    "S2. Intersect [start,end) with the union of shifts, then subtract the union of pauses. Both lists contain (begin,stop) pairs, possibly overlapping or outside the window.",
    "S3. Each incident is (id,priority,begin,stop) with nonempty string id. Repeated IDs denote one incident, with possibly disjoint spans and the same integer priority. Count only eligible minutes from S2.",
    "S4. For each eligible minute affected by incidents, assign it to the lowest priority number, breaking ties by lexicographically smallest id. Merge adjacent minutes with the same winner into maximal spans. Never bridge a gap.",
    "S5. Return dict with eligible (eligible minutes), down (assigned minutes), available (eligible minus down), by_id (dict of assigned minutes for ALL IDs including zero), spans (chronological list of (begin,stop,id) tuples), and uptime_bp (available/eligible times 10000 rounded to nearest integer with ties to even, or None if no eligible time). Use exact arithmetic.",
    "S6. Raise ValueError for reversed intervals including the window, even outside it, and conflicting priorities for an ID even in zero-length spans. Empty intervals are otherwise valid. Other malformed inputs are out of scope.",
    "S7. Python 3.12 standard library only. Work by interval boundaries, never iterate per minute. Document the algorithm and complexity. Modify only duration.py. Preserve tests and destination. Review all criteria and provide a concrete counterexample for any rejection.",
]
START = "def audit(start, end, shifts, pauses, incidents):\n    raise NotImplementedError\n"
VISIBLE = """import unittest
from duration import audit

class Availability(unittest.TestCase):
    def test_overlap(self):
        self.assertEqual(audit(0,10,[(0,6),(4,11)],[(5,7)],
            [('B',2,1,9),('A',1,3,8),('C',3,5,7)]),
            dict(eligible=8,down=6,available=2,by_id={'A':3,'B':3,'C':0},
                 spans=[(1,3,'B'),(3,5,'A'),(7,8,'A'),(8,9,'B')],uptime_bp=2500))
    def test_conflict(self):
        with self.assertRaises(ValueError):
            audit(0,1,[],[],[('A',1,2,3),('A',2,0,0)])
"""

# Minute enumeration is confined to the independent oracle on small windows.
RESERVED = """
import sys, random, copy
from fractions import Fraction
sys.path.insert(0,'.')
from duration import audit
def oracle(lo,hi,shifts,pauses,events):
    covered = lambda spans: {m for a,b in spans for m in range(a,b)}
    live = set(range(lo,hi)) & (covered(shifts) - covered(pauses))
    counts = {i:0 for i,_,_,_ in events}
    spans = []
    for m in sorted(live):
        contenders = [(p,i) for i,p,a,b in events if a<=m<b]
        if contenders:
            i = min(contenders)[1]
            counts[i] += 1
            first = spans.pop()[0] if spans and spans[-1][1:] == (m,i) else m
            spans.append((first,m+1,i))
    up = len(live)-sum(counts.values())
    return dict(eligible=len(live),down=sum(counts.values()),available=up,
        by_id=counts,spans=spans,uptime_bp=round(Fraction(up*10000,len(live))) if live else None)

rng=random.Random(2801)
def span():
    return tuple(sorted(rng.choices(range(-12,25),k=2)))
cases=[(0,32,[(0,32)],[],[('a',0,0,n)]) for n in (1,3)]
cases += [(0,0,[],[],[('x',3,0,0)]),
          (-5,10,[(0,9),(-5,3)],[(4,5),(4,5)],
           [('z',1,-2,10),('a',1,0,2),('a',1,2,7),('d',2,5,6)])]
for _ in range(120):
    cases.append((-8,20,[span() for _ in range(rng.randrange(6))],
        [span() for _ in range(rng.randrange(4))],
        [(i,ord(i)%2,*span()) for i in rng.choices('abcd',k=rng.randrange(10))]))
for case in cases:
    original=copy.deepcopy(case)
    result=audit(*case)
    assert case==original and result==oracle(*original)
    assert all(type(result[k]) is int for k in ('down','eligible','available'))
    assert all(type(x) is int for x in result['by_id'].values())
    assert result['uptime_bp'] is None or type(result['uptime_bp']) is int
for case in [(1,0,[],[],[]),(0,0,[(8,7)],[],[]),(0,1,[],[(4,3)],[]),
             (0,1,[],[],[('a',2,6,5)]),(0,0,[],[],[('a',1,2,2),('a',2,3,3)])]:
    try: audit(*case)
    except ValueError: continue
    raise AssertionError()
print('129/129')
"""

# Deterministic calibration only. Never put this program in a live prompt.
SOLUTION = '''from fractions import Fraction

def audit(start,end,shifts,pauses,incidents):
    """Scan boundary segments in quadratic time with linear storage."""
    bounds={start,end}
    priority={}
    for key,p,a,b in incidents:
        if priority.setdefault(key,p)!=p:
            raise ValueError
    for a,b in [(start,end)]+shifts+pauses+[x[-2:] for x in incidents]:
        if b<a:
            raise ValueError
        bounds.update((a,b))
    counts=dict.fromkeys(priority,0)
    spans=[]
    eligible=0
    points=sorted(x for x in bounds if start<=x<=end)
    for a,b in zip(points,points[1:]):
        if not any(l<=a<r for l,r in shifts) or any(l<=a<r for l,r in pauses):
            continue
        eligible+=b-a
        active=[(p,k) for k,p,l,r in incidents if l<=a<r]
        if active:
            k=min(active)[1]
            counts[k]+=b-a
            if spans and spans[-1][1:]==(a,k):
                a=spans.pop()[0]
            spans.append((a,b,k))
    down=sum(counts.values())
    up=eligible-down
    return dict(eligible=eligible,down=down,available=up,by_id=counts,spans=spans,
                uptime_bp=round(Fraction(up*10000,eligible)) if eligible else None)
'''
FIXTURE = (
    "solution="
    + repr(SOLUTION)
    + """
import json,sys,pathlib
role,scenario=sys.argv[1:]
brief=sys.stdin.read()
assert 'S7.' in brief
path=pathlib.Path('duration.py')
if role=='dev':
    if scenario=='correction' and 'S4 tie' not in brief:
        solution=solution.replace('min(active)','min(reversed(active),key=lambda x:x[0])')
    path.write_text(solution)
    print('{}')
else:
    bad='reversed(active)' in path.read_text()
    print(json.dumps(dict(verdict='changes_requested' if bad else 'approve',
        reason='S4 tie: equal priority must pick smallest ID' if bad else 'S1-S7 reviewed')))
"""
)
