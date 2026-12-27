"""Independent prompt parser and oracle. No imports from the generator."""
import re
import csv
import sys

def solve(prompt):
    def match(pattern):
        return re.fullmatch(pattern,prompt)
    m=match(r"In base (\d+), compute (\d+) \+ (\d+)\. Answer in base (\d+)\.")
    if m:
        base,a,b,out=map(int,m.groups())
        if base!=out:raise ValueError("inconsistent base")
        return radix_sum(a,b,base)
    m=match(r"Add the single-digit numerals (\d+) and (\d+) using radix (\d+); write the sum in that radix\.")
    if m:
        a,b,base=map(int,m.groups());return radix_sum(a,b,base)
    m=match(r"Rule: (add|subtract) (\d+)\. Input: (\d+)\. What is the output\?")
    if m:
        op,k,n=m.groups();return str(int(n)+(1 if op=="add" else -1)*int(k))
    m=match(r"A machine receives (\d+) and increases it by (\d+)\. What number comes out\?")
    if m:return str(sum(map(int,m.groups())))
    m=match(r"Count all letters in the word ([a-z]+)\.|How many alphabetic characters make up ([a-z]+)\?")
    if m:return str(len(re.findall("[a-z]",m.group(1) or m.group(2))))
    m=match(r"Count vowels \(a, e, i, o, u\) in the word ([a-z]+)\.")
    if m:return str(len(re.findall("[aeiou]",m.group(1))))
    m=match(r"An arithmetic sequence starts at (\d+) with common difference (\d+)\. What is term (\d+)\?")
    if not m:m=match(r"The first term is (\d+)\. Add (\d+) each step\. Give the value at position (\d+), counting from 1\.")
    if m:
        x,d,k=map(int,m.groups())
        for _ in range(1,k):x+=d
        return str(x)
    m=match(r"A geometric sequence starts at (\d+) with common ratio (\d+)\. What is term (\d+)\?")
    if m:
        x,r,k=map(int,m.groups())
        for _ in range(1,k):x*=r
        return str(x)
    m=match(r"If (P\d+), then (not )?(Q\d+)\. We know (P\d+)\. Is (Q\d+) true\?")
    if not m:m=match(r"Whenever (P\d+) holds, (not )?(Q\d+) holds\. Assume (P\d+) holds\. Does (Q\d+) hold\?")
    if m:
        p,neg,q,p2,q2=m.groups()
        if p!=p2 or q!=q2:raise ValueError("symbol mismatch")
        return "No" if neg else "Yes"
    raise ValueError(f"unrecognized prompt: {prompt!r}")

def radix_sum(a,b,base):
    if not (0<=a<base and 0<=b<base):raise ValueError("invalid single digit")
    n=a+b
    # Single-digit additions are at most two digits, use quotient/remainder independently.
    q=n//base;r=n-base*q
    return (str(q) if q else "")+"0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"[r]

def verify(row):
    actual=solve(row["prompt"])
    if actual!=row["expected_answer"]:raise ValueError(f'{row["id"]}/{row["version"]}: {actual} != {row["expected_answer"]}')
    if row["family"]=="arithmetic_base":
        base=int(re.search(r"(?:base|radix) (\d+)",row["prompt"]).group(1))
        nums=list(map(int,re.findall(r"\d+",row["prompt"])))
        a,b=(nums[1:3] if row["prompt"].startswith("In base") else nums[0:2])
        if int(row["expected_answer"],base)!=a+b:raise ValueError("numerical check failed")

if __name__=="__main__":
    with open(sys.argv[1],encoding="utf-8",newline="") as f:
        rows=list(csv.DictReader(f))
    for r in rows:verify(r)
    print(f"{len(rows)} actual CSV rows independently verified")
