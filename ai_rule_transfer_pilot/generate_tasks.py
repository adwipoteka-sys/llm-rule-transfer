"""Reconstructed pilot, not a verbatim recovery of Roman's original source."""
import argparse
import csv
from dataclasses import dataclass
from pathlib import Path

DIGITS="0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"
VOWELS=frozenset("aeiou")
VERSIONS=("base","rephrased","rule_changed")
FIELDS=("id","family","split","version","prompt","expected_answer")

def to_base(n,base):
    out=""
    while n:
        n,r=divmod(n,base);out=DIGITS[r]+out
    return out or "0"

@dataclass(frozen=True)
class TaskUnit:
    id: str
    family: str
    split: str
    prompts: tuple
    answers: tuple
    def rows(self):
        return [dict(zip(FIELDS,(self.id,self.family,self.split,v,p,str(a)))) for v,p,a in zip(VERSIONS,self.prompts,self.answers)]

def units():
    # Five groups per family, group 0 = dev, others = held-out values (not held-out templates).
    families=("arithmetic_base","arithmetic_rule","letter_count","sequence","logic_conditional")
    for family in families:
        for i in range(5):
            split="dev" if i==0 else "test"
            if family=="arithmetic_base":
                base=7+i; changed=base+2; a=base-1; b=base-2
                p=(f"In base {base}, compute {a} + {b}. Answer in base {base}.",
                   f"Add the single-digit numerals {a} and {b} using radix {base}; write the sum in that radix.",
                   f"In base {changed}, compute {a} + {b}. Answer in base {changed}.")
                gold=(to_base(a+b,base),to_base(a+b,base),to_base(a+b,changed))
            elif family=="arithmetic_rule":
                n,k=12+7*i,3+i
                p=(f"Rule: add {k}. Input: {n}. What is the output?",
                   f"A machine receives {n} and increases it by {k}. What number comes out?",
                   f"Rule: subtract {k}. Input: {n}. What is the output?")
                gold=(n+k,n+k,n-k)
            elif family=="letter_count":
                word=("planet","circuit","library","equation","velocity")[i]
                p=(f"Count all letters in the word {word}.",
                   f"How many alphabetic characters make up {word}?",
                   f"Count vowels (a, e, i, o, u) in the word {word}.")
                gold=(len(word),len(word),sum(c in VOWELS for c in word))
            elif family=="sequence":
                first,step,k=2+i,3+i,4+i
                p=(f"An arithmetic sequence starts at {first} with common difference {step}. What is term {k}?",
                   f"The first term is {first}. Add {step} each step. Give the value at position {k}, counting from 1.",
                   f"A geometric sequence starts at {first} with common ratio {step}. What is term {k}?")
                gold=(first+(k-1)*step,first+(k-1)*step,first*step**(k-1))
            else:
                # Abstract symbols avoid confounding real-world knowledge with the hypothetical rule.
                p1,q1=f"P{i+1}",f"Q{i+1}"
                neg=bool(i%2)
                a="No" if neg else "Yes"; b="Yes" if neg else "No"
                rhs=("not " if neg else "")+q1
                changed=("" if neg else "not ")+q1
                ask=f"We know {p1}. Is {q1} true?"
                p=(f"If {p1}, then {rhs}. {ask}",
                   f"Whenever {p1} holds, {rhs} holds. Assume {p1} holds. Does {q1} hold?",
                   f"If {p1}, then {changed}. {ask}")
                gold=(a,a,b)
            if gold[0]!=gold[1] or gold[0]==gold[2]: raise ValueError((family,i,gold))
            yield TaskUnit(f"{family}-{i:02}",family,split,p,gold)

def generate():
    return [r for u in units() for r in u.rows()]

def write_csv(rows,f):
    writer=csv.DictWriter(f,fieldnames=FIELDS);writer.writeheader();writer.writerows(rows)

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--out",default="tasks.csv");args=p.parse_args()
    rows=generate()
    with Path(args.out).open("w",encoding="utf-8",newline="") as f:write_csv(rows,f)
    print(f"{len(rows)} tasks written to {args.out}")
