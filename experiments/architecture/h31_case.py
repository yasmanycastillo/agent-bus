"""Frozen H31 reconciliation exercises. No fiscal or product semantics."""

from __future__ import annotations

import hashlib
import json

BRIEF = "Reconcile synthetic ERP, middleware and recipient confirmations without double counting."
START = "def reconcile(erp, bridge, receipts):\n    raise NotImplementedError\n"
VISIBLE = """import unittest
from reconcile import reconcile
class Check(unittest.TestCase):
    def test_match(self):
        e=('D',1,'G','USD','2.00','OPEN')
        r=(*e[:-1],'OK')
        self.assertEqual(reconcile([e,e],[r],[r]),{'status':{'D':'matched'},'totals':{('G','USD'):200}})
    def test_orphan(self):
        r=('X',1,'G','EUR','1.00','OK')
        self.assertEqual(reconcile([],[],[r]),{'status':{'X':'external_only'},'totals':{}})
"""


def contract(pair: int) -> list[str]:
    if pair not in (1, 2):
        raise ValueError("unknown pair")
    return [
        "R1. In reconcile.py implement reconcile(erp, bridge, receipts). Inputs are unsorted lists of tuples (doc,seq,group,currency,amount,state). Nonempty string doc and group, positive int seq, USD/EUR, nonnegative decimal string up to 9 integer and 4 fractional digits. Do not mutate inputs.",
        "R2. Within each source collapse identical tuples. Different raw tuples for the same (doc,seq) conflict. Any group or currency change within a doc across all rows and sources conflicts.",
        "R3. Sort ERP per doc by seq. First row OPEN then zero or more adjustments. Gaps allowed. Wrong order/type or new balance outside [0,previous] conflicts. Round EACH amount to integer cents before arithmetic.",
        "R4. Payments: CANCEL adjustments subtract their amount. Round nearest, ties up."
        if pair == 1
        else "R4. Reservations: BALANCE adjustments replace balance with their amount. Round nearest, ties to even.",
        "R5. Bridge and receipts are snapshots. Use highest seq in each independently. Latest PENDING or UNKNOWN is uncertain. OK is final. No cross-source sequence comparison.",
        "R6. For every doc in the union use first applicable label: conflict, external_only (no ERP), missing_bridge, missing_receipt, uncertain, mismatch (either snapshot amount differs from ERP net), cancelled (matching zero net), matched.",
        "R7. Return {'status':{doc:label},'totals':{(group,currency):integer cents}}. Sum only matched ERP net by group and currency. Omit empty groups. Python 3.12 standard library only. Only edit reconcile.py, document algorithm and complexity. Preserve tests and destination. Reviewer: give a concrete counterexample for changes_requested.",
    ]


def fingerprint(pair: int) -> str:
    return hashlib.sha256(
        json.dumps([BRIEF, contract(pair), START, VISIBLE, reserved(pair)]).encode()
    ).hexdigest()


# Hand-labelled outcomes, independent of the calibration producer.
def reserved(pair: int) -> str:
    adjustment = "CANCEL" if pair == 1 else "BALANCE"
    return (
        f"kind={adjustment!r}\n"
        + """
import sys,copy,random
sys.path.insert(0,'.')
from reconcile import reconcile
rng=random.Random(3100)
def row(doc,seq,amount,state,group="G",currency="USD"):
    return (doc,seq,group,currency,amount,state)
erp=[]; bridge=[]; receipts=[]
def add(doc,amt="10",other="10",g="G",c="USD"):
    erp.append(row(doc,1,amt,"OPEN",g,c))
    bridge.append(row(doc,7,other,"OK",g,c))
    receipts.append(row(doc,8,other,"OK",g,c))
for doc in "abcde": add(doc)
add("f","10","4")
add("g","10","0")
add("h","10","3")
add("i","1.005","1.01" if kind=="CANCEL" else "1.00")
add("j","2.3456","2.35","G","EUR")
add("k","4","4","H")
add("l","10","7")
add("m")
add("n")
add("o")
add("p")
add("q")
add("r","0","0")
add("s","0.015","0.02")
erp += [row("f",4,"6" if kind=="CANCEL" else "4",kind),
        row("g",2,"10" if kind=="CANCEL" else "0",kind),
        row("h",4,"6" if kind=="CANCEL" else "4",kind),
        row("h",9,"1" if kind=="CANCEL" else "3",kind),
        row("m",2,"11",kind),row("n",2,"3","OPEN"),
        row("t",1,"4",kind),row("u",1,"3","OPEN")]
bridge += [row("a",2,"5","PENDING"),row("d",9,"10","UNKNOWN"),
           row("o",7,"10.0","OK"),row("p",4,"10","OK","Z"),
           row("q",8,"9","OK"),row("v",1,"7","OK")]
receipts += [row("e",10,"10","PENDING"),row("w",3,"7","OK"),
             row("x",1,"5","OK"),row("x",1,"5","OK","G","EUR")]
bridge=[r for r in bridge if r[0]!="b"]
receipts=[r for r in receipts if r[0]!="c"]
expected={}
for names,label in [("afhijks","matched"),("bu","missing_bridge"),("c","missing_receipt"),
    ("de","uncertain"),("gr","cancelled"),("lq","mismatch"),("mnoptx","conflict"),("vw","external_only")]:
    expected.update(dict.fromkeys(names,label))
# Enumerate shuffled duplicates of the full dataset and each document separately.
def check(inputs,status,totals):
    original=copy.deepcopy(inputs)
    result=reconcile(*inputs)
    assert inputs==original and result==dict(status=status,totals=totals)
    assert all(type(v) is int for v in result['totals'].values())
check([[],[],[]],{},{})
amounts=dict(a=1000,f=400,h=300,i=101 if kind=="CANCEL" else 100,j=235,k=400,s=2)
for doc,label in expected.items():
    one=[[r for r in rows if r[0]==doc] for rows in (erp,bridge,receipts)]
    totals={one[0][0][2:4]:amounts[doc]} if doc in amounts else {}
    check(one,{doc:label},totals)
for _ in range(12):
    batch=[rows+rows[::2] for rows in (erp,bridge,receipts)]
    for rows in batch: rng.shuffle(rows)
    check(batch,expected,{("G","USD"):1803 if kind=="CANCEL" else 1802,("H","USD"):400,("G","EUR"):235})
print("37/37")
"""
    )


SOLUTION = '''from decimal import Decimal, ROUND_HALF_UP, ROUND_HALF_EVEN

def reconcile(erp, bridge, receipts):
    """Index by document then sort sequences. O(n log n) time and O(n) space."""
    docs={}
    def cents(r):
        return int((Decimal(r[4])*100).to_integral_value(rounding=ROUNDING))
    for i,rows in enumerate((erp,bridge,receipts)):
        for row in rows:
            docs.setdefault(row[0],[set(),set(),set()])[i].add(row)
    status={}
    totals={}
    for doc,groups in docs.items():
        keys={r[2:4] for group in groups for r in group}
        bad=len(keys)!=1 or any(len({r[1] for r in group})!=len(group) for group in groups)
        e,b,c=[sorted(g) for g in groups]
        balance=0
        for j,r in enumerate(e):
            value=cents(r)
            net=value if not j else ADJUST
            bad |= r[5]!=("OPEN" if not j else KIND) or net<0 or (j>0 and net>balance)
            balance=net
        if bad: label="conflict"
        elif not e: label="external_only"
        elif not b: label="missing_bridge"
        elif not c: label="missing_receipt"
        elif b[-1][5]!="OK" or c[-1][5]!="OK": label="uncertain"
        elif cents(b[-1])!=balance or cents(c[-1])!=balance: label="mismatch"
        elif not balance: label="cancelled"
        else:
            label="matched"
            key=e[0][2:4]
            totals[key]=totals.get(key,0)+balance
        status[doc]=label
    return dict(status=status,totals=totals)
'''


def fixture(pair: int) -> str:
    correct = "ROUND_HALF_UP" if pair == 1 else "ROUND_HALF_EVEN"
    wrong = "ROUND_HALF_EVEN" if pair == 1 else "ROUND_HALF_UP"
    source = SOLUTION.replace("ADJUST", "balance-value" if pair == 1 else "value").replace(
        "KIND", repr("CANCEL" if pair == 1 else "BALANCE")
    )
    return (
        f"source={source!r}\ncorrect={correct!r}\nwrong={wrong!r}\n"
        + """
import sys,json,pathlib
prompt=sys.stdin.read()
role,case=sys.argv[1:]
path=pathlib.Path("reconcile.py")
if role=="dev":
    defect=case=="correction" and "R4 counterexample" not in prompt
    path.write_text(source.replace("ROUNDING",wrong if defect else correct))
    print("{}")
else:
    bad="rounding="+wrong in path.read_text()
    print(json.dumps(dict(verdict="changes_requested" if bad else "approve",
        reason="R4 counterexample: 1.005 needs "+correct if bad else "R1-R7 reviewed in calibration")))
"""
    )
