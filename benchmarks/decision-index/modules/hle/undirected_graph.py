"""Closed finite undirected graph witnesses; independent structural audit."""
from collections import deque
from fractions import Fraction
from itertools import combinations
import re

_GRAPH=re.compile(r"Let G be an undirected(?: simple)? graph with vertices \{([A-Z](?:,\s*[A-Z]){0,7})\} and edges \{([^}]*)\}\. (.+?)[?.]?",re.I)


def _connected(vertices,edges):
    remaining=set(vertices); count=0
    while remaining:
        queue=[remaining.pop()];count+=1
        while queue:
            x=queue.pop()
            next_set={b if a==x else a for a,b in edges if x in (a,b)} & remaining
            remaining-=next_set;queue.extend(next_set)
    return count


def _forest(vertices,edges):
    roots={v:v for v in vertices}
    def root(v):
        while v!=roots[v]:v=roots[v]
        return v
    for a,b in edges:
        x,y=root(a),root(b)
        roots[x]=y
    return len({root(v) for v in vertices})


def _determinant(matrix):
    a=[list(map(Fraction,row)) for row in matrix];result=Fraction(1)
    for j in range(len(a)):
        pivot=next((i for i in range(j,len(a)) if a[i][j]),None)
        if pivot is None:return 0
        if pivot!=j:a[j],a[pivot]=a[pivot],a[j];result=-result
        d=a[j][j];result*=d
        for i in range(j+1,len(a)):
            k=a[i][j]/d
            a[i]=[u-k*v for u,v in zip(a[i],a[j])]
    return result


def _trees(vertices,edges,audit):
    n=len(vertices)
    if audit:
        return sum(_forest(vertices,subset)==1 for subset in combinations(edges,n-1))
    matrix=[[0]*n for _ in range(n)]
    for a,b in edges:
        i,j=vertices.index(a),vertices.index(b)
        matrix[i][i]+=1;matrix[j][j]+=1
        matrix[i][j]-=1;matrix[j][i]-=1
    v=_determinant([row[:-1] for row in matrix[:-1]])
    if v<0 or v.denominator!=1:raise ValueError("invalid Laplacian cofactor")
    return int(v)


def _distance(vertices,edges,start,end,audit):
    if audit:
        # Relax every undirected edge n-1 times. Infinity is not a candidate.
        d={v:len(vertices) for v in vertices};d[start]=0
        for _ in range(len(vertices)-1):
            for a,b in edges:
                d[a]=min(d[a],d[b]+1);d[b]=min(d[b],d[a]+1)
        return d[end] if d[end]<len(vertices) else None
    d={start:0};queue=deque([start])
    while queue:
        x=queue.popleft()
        if x==end:return d[x]
        for a,b in edges:
            if x not in (a,b):continue
            y=b if x==a else a
            if y not in d:d[y]=d[x]+1;queue.append(y)
    return None


def derive(q,audit=False):
    m=_GRAPH.fullmatch(q)
    if not m:return None
    vertices=tuple(sorted(x.strip() for x in m[1].split(",")))
    if len(set(vertices))!=len(vertices):return None
    raw=m[2].strip(); edges=[]
    if raw:
        pattern=re.compile(r"\(\s*([A-Z])\s*,\s*([A-Z])\s*\)")
        pos=0
        while pos<len(raw):
            p=pattern.match(raw,pos)
            if not p:return None
            a,b=p.groups()
            if a==b or a not in vertices or b not in vertices:return None
            edges.append(tuple(sorted((a,b))))
            pos=p.end()
            if pos==len(raw):break
            sep=re.match(r",\s*",raw[pos:])
            if not sep:return None
            pos+=sep.end()
            if pos==len(raw):return None
    if len(set(edges))!=len(edges) or len(edges)>18:return None
    edges=tuple(sorted(edges))
    request=m[3]
    if re.fullmatch(r"(?:how many|what is the number of) connected components(?: does G have| are there)?",request,re.I):
        mode="components";result=(_forest if audit else _connected)(vertices,edges)
    elif re.fullmatch(r"(?:how many|what is the number of) spanning trees(?: does G have| are there)?",request,re.I):
        mode="trees";result=_trees(vertices,edges,audit)
    elif (d:=re.fullmatch(r"(?:what is|find) the (?:shortest[- ]path )?distance (?:from|between) ([A-Z]) (?:to|and) ([A-Z])",request,re.I)) and all(v in vertices for v in d.groups()):
        mode=f"distance {d[1]} {d[2]}";result=_distance(vertices,edges,*d.groups(),audit)
    else:return None
    if result is None:return None
    return "hle.undirected_graph."+mode.split()[0],result,(f"vertices={vertices}",f"edges={edges}",f"operation={mode}")
