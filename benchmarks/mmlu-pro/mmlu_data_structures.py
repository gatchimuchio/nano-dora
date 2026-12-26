# SPDX-License-Identifier: Apache-2.0
"""Simulate bounded hash tables, search trees, heaps and stable sorting."""
import re
from mmlu_model_support import clean,seq,SEQ,result,vector_result

def _integers(raw):
    x=seq(raw)
    if any(v.denominator!=1 or abs(v)>10**9 for v in x):raise ValueError("bounded integer array")
    return tuple(int(v) for v in x)

def _tree(xs):
    left={};right={};root=xs[0]
    for x in xs[1:]:
        node=root
        while True:
            if x==node:raise ValueError("duplicates need insertion convention")
            children=left if x<node else right
            if node not in children:children[node]=x;break
            node=children[node]
    return root,left,right

def infer(question,choices):
    q=clean(question)
    try:
        m=re.fullmatch(rf"(?:linear probing hash table|hash table with linear probing)(?: model)?:\s*table size\s*=\s*(\d+);\s*hash function\s*=\s*(?:h\(k\)\s*=\s*)?k\s*(?:mod|%)\s*(\d+);\s*(?:keys|insertion order)\s*=\s*({SEQ})\s*[.;]\s*(?:find|what is|calculate) (?:the )?(.+)",q)
        if m:
            n,b=int(m[1]),int(m[2]);xs=_integers(m[3]);t=m[4]
            if not 1<=n<=1000 or b!=n or len(set(xs))!=len(xs) or len(xs)>n:return None
            table=[None]*n;probes={};slots={}
            for key in xs:
                counts=1;i=key%n
                while table[i] is not None:
                    i=(i+1)%n;counts+=1
                    if counts>n:return None
                table[i]=key;probes[key]=counts;slots[key]=i
            if t=="total insertion probes":v=sum(probes.values())
            elif t=="total insertion collisions":v=sum(probes.values())-len(xs)
            elif t=="mean successful search probes":v=sum(probes.values())/len(xs)
            elif t=="load factor":v=len(xs)/n
            elif m2:=re.fullmatch(r"(slot index|number of insertion probes|number of insertion collisions) (?:of|for) key (-?\d+)",t):
                key=int(m2[2]);v=slots[key] if m2[1]=="slot index" else probes[key]-int("collisions" in m2[1])
            else:return None
            return result("datastruct_hash_linear","simulate mod-table hash and wraparound linear probes, beginning with empty table",v,choices,approximate=t.startswith("mean"))
        m=re.fullmatch(rf"(?:unbalanced |ordinary )?binary search tree(?: model)?:\s*(?:keys inserted in order|insertion order|keys)\s*[:=]\s*({SEQ})\s*[.;]\s*(?:find|calculate|what is) (?:the )?(.+)",q)
        if m:
            xs=_integers(m[1]);root,l,r=_tree(xs);t=m[2]
            def traversal(node,mode):
                if node is None:return ()
                x=traversal(l.get(node),mode);y=traversal(r.get(node),mode)
                return (node,)+x+y if mode=="preorder" else x+y+(node,) if mode=="postorder" else x+(node,)+y
            if t in ("inorder traversal","preorder traversal","postorder traversal"):return vector_result("datastruct_bst_traversal","construct exact BST by distinct insertion-order comparisons",traversal(root,t.split()[0]),choices)
            def height(node):return -1 if node is None else 1+max(height(l.get(node)),height(r.get(node)))
            if t=="height in edges":v=height(root)
            elif t=="height in nodes":v=1+height(root)
            elif t=="number of leaves":v=sum(x not in l and x not in r for x in xs)
            elif m2:=re.fullmatch(r"(depth in edges|number of key comparisons to (?:find|search for)) key (-?\d+)",t):
                node=root;key=int(m2[2]);d=0
                while node is not None and node!=key:
                    d+=1;node=(l if key<node else r).get(node)
                if node is None and "depth" in m2[1]:return None
                v=d+(node is not None) if "comparisons" in m2[1] else d
            else:return None
            return result("datastruct_bst_metric","traverse constructed BST, retain edge-count or comparison convention",v,choices)
        m=re.fullmatch(rf"(min|max)[- ]binary heap(?: model)?:\s*(?:keys inserted in order|insertion order|keys)\s*[:=]\s*({SEQ})\s*[.;]\s*(?:find|what is) (?:the )?(heap array|heap array after removing root)",q)
        if m:
            xs=_integers(m[2]);sign=1 if m[1]=="min" else -1;h=[]
            for x in xs:
                h.append(x);i=len(h)-1
                while i>0:
                    p=(i-1)//2
                    if sign*h[p]<=sign*h[i]:break
                    h[p],h[i]=h[i],h[p];i=p
            if "removing" in m[3]:
                tail=h.pop()
                if not h:return None
                h[0]=tail;i=0
                while 2*i+1<len(h):
                    c=2*i+1
                    if c+1<len(h) and sign*h[c+1]<sign*h[c]:c+=1
                    if sign*h[i]<=sign*h[c]:break
                    h[i],h[c]=h[c],h[i];i=c
            return vector_result("datastruct_heap_array","insert with parent swaps; remove root with last leaf and sift down; break equal-child ties left",h,choices)
        m=re.fullmatch(rf"(?:ascending )?(insertion sort|selection sort|bubble sort)(?: model)?:\s*(?:initial array|array)\s*[:=]\s*({SEQ})\s*[.;]\s*(?:find|what is|calculate) (?:the )?(.+)",q)
        if m:
            a=list(_integers(m[2]));t=m[3];n=len(a)
            count=0;swaps=0;shifts=0;states=[]
            if m[1]=="insertion sort":
                for i in range(1,n):
                    x=a[i];j=i-1
                    while j>=0:
                        count+=1
                        if a[j]<=x:break
                        a[j+1]=a[j];shifts+=1;j-=1
                    a[j+1]=x;states.append(tuple(a))
            elif m[1]=="selection sort":
                for i in range(n-1):
                    j=min(range(i,n),key=lambda k:a[k]);count+=n-i-1
                    if i!=j:a[j],a[i]=a[i],a[j];swaps+=1
                    states.append(tuple(a))
            else:
                for i in range(n-1):
                    for j in range(n-1-i):
                        count+=1
                        if a[j]>a[j+1]:a[j],a[j+1]=a[j+1],a[j];swaps+=1
                    states.append(tuple(a))
            if m2:=re.fullmatch(r"array after (\d+) complete pass(?:es)?",t):
                i=int(m2[1])-1
                if not 0<=i<len(states):return None
                return vector_result("datastruct_sort_pass","simulate full passes without early stopping, ascending order",states[i],choices)
            if t=="number of shifts" and m[1]=="insertion sort":v=shifts
            elif t=="number of swaps" and m[1]!="insertion sort":v=swaps
            elif t=="number of key comparisons without early stopping":v=count
            elif t=="number of key comparisons" and m[1] in ("insertion sort","selection sort"):v=count
            else:return None
            return result("datastruct_sort_metric","ascending sort with explicitly specified counting conventions",v,choices)
    except (ValueError,IndexError,KeyError,OverflowError,RecursionError):return None
