# SPDX-License-Identifier: Apache-2.0
"""Independent closed simple graph algorithms on natural-language inventories."""
from collections import deque
from functools import cached_property
from fractions import Fraction
from itertools import combinations
import heapq
import re
from mmlu_r45_ops_common import answer, bfs, distinct_names, integer, number, safe_infer, symbol, unique_max, unique_min

V=r"([a-z][a-z0-9_]{0,23})"

class Graph:
    def __init__(self,vertices,entries,directed):
        self.vertices=tuple(sorted(vertices));self.v=frozenset(vertices);self.directed=directed
        self.adj={x:set() for x in self.v};self.rev={x:set() for x in self.v};self.edges={}
        for a,b,w in entries:
            if a not in self.v or b not in self.v or a==b or not w>0:raise ValueError("edge outside closed simple graph")
            k=(a,b) if directed else tuple(sorted((a,b)))
            if k in self.edges:raise ValueError("duplicate graph edge")
            self.edges[k]=w;self.adj[a].add(b);self.rev[b].add(a)
            if not directed:self.adj[b].add(a);self.rev[a].add(b)
        self.trace=f"closed {'directed' if directed else 'undirected'} graph; vertices={list(self.vertices)}; edges={sorted(self.edges.items())}"
    @cached_property
    def weak(self):return {x:self.adj[x]|self.rev[x] for x in self.v}
    @cached_property
    def ds(self):return {x:bfs(self.adj,x) for x in self.v}
    @cached_property
    def dw(self):return {x:bfs(self.weak,x) for x in self.v}
    @cached_property
    def comps(self):
        left=set(self.v);g=[]
        while left:
            c=set(self.dw[min(left)]);g.append(frozenset(c));left-=c
        return tuple(g)
    @cached_property
    def strong(self):
        left=set(self.v);g=[]
        while left:
            a=min(left);c={b for b in self.ds[a] if a in self.ds[b]}
            g.append(frozenset(c));left-=c
        return tuple(g)
    @cached_property
    def degrees(self):return {x:len(self.adj[x]) for x in self.v}
    @cached_property
    def indegrees(self):return {x:len(self.rev[x]) for x in self.v}
    @cached_property
    def topo_count(self):
        if not self.directed or len(self.v)>14:raise ValueError("topological counting boundary")
        vs=self.vertices;index={x:i for i,x in enumerate(vs)};need=[]
        for x in vs:need.append(sum(1<<index[y] for y in self.rev[x]))
        full=(1<<len(vs))-1;dp={0:1}
        for mask in range(full):
            if mask not in dp:continue
            for i,p in enumerate(need):
                bit=1<<i
                if not mask&bit and p&mask==p:dp[mask|bit]=dp.get(mask|bit,0)+dp[mask]
        return dp.get(full,0)
    @cached_property
    def is_dag(self):
        if not self.directed:raise ValueError("directed graph required")
        deg=self.indegrees.copy();q=deque(x for x in self.v if not deg[x]);n=0
        while q:
            a=q.popleft();n+=1
            for b in self.adj[a]:
                deg[b]-=1
                if not deg[b]:q.append(b)
        return n==len(self.v)
    @cached_property
    def bipartite(self):
        if self.directed:raise ValueError("undirected graph required")
        color={}
        for v in self.vertices:
            if v in color:continue
            color[v]=0;q=deque([v])
            while q:
                a=q.popleft()
                for b in self.adj[a]:
                    if b not in color:color[b]=1-color[a];q.append(b)
                    elif color[b]==color[a]:return False
        return True
    def _count_after_delete(self,vertex=None,edge=None):
        adj={x:set(y for y in self.adj[x] if y!=vertex) for x in self.vertices if x!=vertex}
        if edge is not None:
            a,b=edge;adj[a].discard(b);adj[b].discard(a)
        remaining=set(adj);n=0
        while remaining:
            n+=1;remaining-=set(bfs(adj,min(remaining)))
        return n
    @cached_property
    def bridges(self):
        if self.directed:raise ValueError("undirected graph required")
        return tuple(e for e in sorted(self.edges) if self._count_after_delete(edge=e)>len(self.comps))
    @cached_property
    def cuts(self):
        if self.directed:raise ValueError("undirected graph required")
        return frozenset(x for x in self.v if self._count_after_delete(vertex=x)>len(self.comps))
    @cached_property
    def eccentric(self):
        if self.directed or len(self.comps)!=1:raise ValueError("connected undirected graph required")
        return {x:max(d.values()) for x,d in self.ds.items()}
    @cached_property
    def mst_weight(self):
        if self.directed or len(self.comps)!=1:raise ValueError("connected undirected graph required")
        par={x:x for x in self.v}
        def root(x):
            while par[x]!=x:x=par[x]
            return x
        total=Fraction(0);count=0
        for (a,b),w in sorted(self.edges.items(),key=lambda p:(p[1],p[0])):
            x,y=root(a),root(b)
            if x!=y:par[x]=y;total+=w;count+=1
        if count!=len(self.v)-1:raise ValueError("no spanning tree")
        return total
    def weighted(self,a):
        dist={a:Fraction(0)};q=[(Fraction(0),a)]
        while q:
            d,x=heapq.heappop(q)
            if dist[x]!=d:continue
            for y in self.adj[x]:
                k=(x,y) if self.directed else tuple(sorted((x,y)));nd=d+self.edges[k]
                if y not in dist or nd<dist[y]:dist[y]=nd;heapq.heappush(q,(nd,y))
        return dist
    def walkcount(self,a,b,n):
        if not 0<=n<=100:raise ValueError("walk length boundary")
        cur={x:int(x==a) for x in self.v}
        for _ in range(n):
            cur={x:sum(cur[y] for y in self.rev[x]) for x in self.v}
        return cur[b]
    def pathcount(self,a,b):
        dist=self.ds[a]
        if b not in dist:return 0
        counts={a:1}
        for x in sorted(dist,key=lambda z:dist[z]):
            if x==a:continue
            counts[x]=sum(counts[y] for y in self.rev[x] if y in dist and dist[y]+1==dist[x])
        return counts[b]
    def hamiltonian(self,cycle):
        if len(self.v)>14:raise ValueError("Hamiltonian subset boundary")
        vs=self.vertices;indices={x:i for i,x in enumerate(vs)};full=(1<<len(vs))-1
        if cycle and not self.directed and len(vs)<3:return False
        starts=[0] if cycle else range(len(vs))
        if cycle and len(vs)<2:return False
        for a in starts:
            end={1<<a:{a}}
            for mask in range(1,full+1):
                if mask not in end:continue
                if mask==full and (not cycle or any(vs[a] in self.adj[vs[x]] for x in end[mask])):return True
                for x in end[mask]:
                    for y in self.adj[vs[x]]:
                        b=indices[y]
                        if not mask&(1<<b):end.setdefault(mask|(1<<b),set()).add(b)
        return False
    def max_subset(self,clique):
        if self.directed or len(self.v)>15:raise ValueError("subset boundary")
        for k in range(len(self.v),0,-1):
            for ss in combinations(self.vertices,k):
                if all((b in self.adj[a])==clique for a,b in combinations(ss,2)):return k
        return 0
    def chromatic(self):
        if self.directed or len(self.v)>13:raise ValueError("coloring boundary")
        order=sorted(self.v,key=lambda x:(-len(self.adj[x]),x));color={}
        def trial(k,i):
            if i==len(order):return True
            x=order[i];bad={color[a] for a in self.adj[x] if a in color}
            for c in range(k):
                if c in bad:continue
                color[x]=c
                if trial(k,i+1):return True
                del color[x]
            return False
        for k in range(1,len(order)+1):
            if trial(k,0):return k
        raise ValueError("coloring absent")
    def dag_paths(self,a,b):
        if not self.is_dag or a not in self.v or b not in self.v or a==b:raise ValueError("DAG with distinct endpoints required")
        deg=self.indegrees.copy();q=deque(x for x in self.v if not deg[x]);cnt={x:int(x==a) for x in self.v}
        while q:
            x=q.popleft()
            for y in self.adj[x]:
                cnt[y]+=cnt[x];deg[y]-=1
                if not deg[y]:q.append(y)
        return cnt[b]
    def girth(self):
        if self.directed:raise ValueError("undirected graph required")
        best=None
        for x in self.v:
            d={x:0};p={x:None};q=deque([x])
            while q:
                a=q.popleft()
                for b in self.adj[a]:
                    if b not in d:d[b]=d[a]+1;p[b]=a;q.append(b)
                    elif p[a]!=b and p[b]!=a:
                        n=d[a]+d[b]+1;best=n if best is None else min(best,n)
        if best is None:raise ValueError("acyclic; no girth")
        return best
    def active_connected(self):
        active={x for x in self.v if self.weak[x]}
        return not active or active<=set(self.dw[min(active)])
    def euler(self,circuit):
        if not self.active_connected():return False
        if self.directed:
            d=[self.degrees[x]-self.indegrees[x] for x in self.v]
            return all(x==0 for x in d) if circuit else (all(x==0 for x in d) or sorted(x for x in d if x)==[-1,1])
        odd=sum(d%2 for d in self.degrees.values());return odd==0 if circuit else odd in (0,2)

def parse(parts):
    if len(parts)!=2:return None
    a=re.fullmatch(r"(?:the|a) (directed|undirected) graph has (?:the following )?vertices:? (.+)",parts[0])
    b=re.fullmatch(r"(?:its |the )?(?:complete )?(weighted )?edge list is:? (.+)",parts[1])
    if not a or not b:return None
    vertices=distinct_names(a[2],limit=40);directed=a[1]=="directed";w=bool(b[1]);s=b[2]
    if s in ("none","empty","{}","[]"):return Graph(vertices,(),directed)
    entries=[]
    sep=r"\s*->\s*" if directed else r"\s*-\s*"
    pat=V+sep+V+(r"\s*:\s*(.+)" if w else "")
    for x in s.split(","):
        z=re.fullmatch(pat,x.strip())
        if not z:raise ValueError("explicit complete edge required")
        entries.append((z[1],z[2],number(z[3]) if w else Fraction(1)))
    return Graph(vertices,entries,directed)

def solve(parts,q):
    g=parse(parts)
    if g is None:return None
    n=len(g.v);m=len(g.edges);und=not g.directed
    def ret(rule,v,kind="number"):return answer("graph_"+rule,v,kind,g.trace)
    query=re.sub(r"^(?:what is the |what are the |calculate the |find the |give the |how many )","",q)
    # Exact graph-wide requests. Directed-specific and undirected-specific
    # concepts deliberately do not cross domains.
    common={
      "number of vertices":lambda:n,"vertex count":lambda:n,
      "number of edges":lambda:m,"edge count":lambda:m,
      "number of isolated vertices":lambda:sum(not g.weak[x] for x in g.v),
      "number of weakly connected components":lambda:len(g.comps),
      "number of strongly connected components":lambda:len(g.strong),
      "largest weak component size":lambda:max(map(len,g.comps)),
      "largest strong component size":lambda:max(map(len,g.strong)),
      "number of reachable distinct ordered vertex pairs":lambda:sum(len(d)-1 for d in g.ds.values()),
      "number of sources":lambda:sum(not x for x in g.rev.values()),
      "number of sinks":lambda:sum(not x for x in g.adj.values()),
      "maximum outdegree":lambda:max(g.degrees.values()),"minimum outdegree":lambda:min(g.degrees.values()),
      "maximum indegree":lambda:max(g.indegrees.values()),"minimum indegree":lambda:min(g.indegrees.values()),
      "transitive closure edge count excluding loops":lambda:sum(len(d)-1 for d in g.ds.values()),
      "number of topological orderings":lambda:g.topo_count,
      "total edge weight":lambda:sum(g.edges.values(),Fraction(0)),
    }
    onlyu={
      "number of components":lambda:len(g.comps),"number of connected components":lambda:len(g.comps),
      "number of leaves":lambda:sum(d==1 for d in g.degrees.values()),
      "number of odd degree vertices":lambda:sum(d%2 for d in g.degrees.values()),
      "number of even degree vertices":lambda:sum(d%2==0 for d in g.degrees.values()),
      "maximum degree":lambda:max(g.degrees.values()),"minimum degree":lambda:min(g.degrees.values()),
      "degree sum":lambda:sum(g.degrees.values()),
      "graph density":lambda:Fraction(2*m,n*(n-1)),
      "complement edge count":lambda:n*(n-1)//2-m,
      "number of triangles":lambda:sum(all(y in g.adj[x] for x,y in combinations(s,2)) for s in combinations(g.vertices,3)),
      "number of bridges":lambda:len(g.bridges),
      "number of articulation vertices":lambda:len(g.cuts),
      "cycle rank":lambda:m-n+len(g.comps),
      "diameter":lambda:max(g.eccentric.values()),"radius":lambda:min(g.eccentric.values()),
      "girth":g.girth,"minimum spanning tree weight":lambda:g.mst_weight,
      "clique number":lambda:g.max_subset(True),"independence number":lambda:g.max_subset(False),
      "chromatic number":g.chromatic,
    }
    onlyd={
      "directed graph density":lambda:Fraction(m,n*(n-1)),
      "directed complement edge count":lambda:n*(n-1)-m,
      "number of directed cycles of length two":lambda:sum(a in g.adj[b] for a,b in g.edges)//2,
    }
    d={**common,**(onlyu if und else onlyd)}
    if query in d:return ret(query.replace(" ","_"),d[query]())
    checks={
      "is the graph weakly connected":lambda:len(g.comps)==1,
      "is the graph strongly connected":lambda:len(g.strong)==1,
      "does the graph have an euler trail":lambda:g.euler(False),
      "does the graph have an euler circuit":lambda:g.euler(True),
      "does the graph have a hamiltonian path":lambda:g.hamiltonian(False),
      "does the graph have a hamiltonian cycle":lambda:g.hamiltonian(True),
    }
    if und:checks.update({
      "is the graph connected":lambda:len(g.comps)==1,"is the graph bipartite":lambda:g.bipartite,
      "is the graph a tree":lambda:len(g.comps)==1 and m==n-1,
      "is the graph a forest":lambda:m==n-len(g.comps),
      "does the graph contain a cycle":lambda:m>n-len(g.comps),
      "is the graph complete":lambda:m==n*(n-1)//2,
      "is the graph regular":lambda:len(set(g.degrees.values()))==1,
      "is the graph a path":lambda:n==1 or len(g.comps)==1 and m==n-1 and max(g.degrees.values())<=2,
      "is the graph a simple cycle":lambda:n>=3 and len(g.comps)==1 and set(g.degrees.values())=={2},
    })
    else:checks.update({
      "is the graph acyclic":lambda:g.is_dag,"is the graph a dag":lambda:g.is_dag,
      "does the graph contain a directed cycle":lambda:not g.is_dag,
      "does the graph have a unique topological ordering":lambda:g.topo_count==1,
      "is the directed graph complete":lambda:m==n*(n-1),
    })
    if q in checks:return ret(q.replace(" ","_"),checks[q](),"bool")
    sets={"isolated vertices":lambda:frozenset(x for x in g.v if not g.weak[x]),
          "sources":lambda:frozenset(x for x in g.v if not g.rev[x]),
          "sinks":lambda:frozenset(x for x in g.v if not g.adj[x])}
    if und:sets.update({"articulation vertices":lambda:g.cuts,"leaves":lambda:frozenset(x for x in g.v if g.degrees[x]==1),
         "center vertices":lambda:frozenset(x for x,d in g.eccentric.items() if d==min(g.eccentric.values())),
         "peripheral vertices":lambda:frozenset(x for x,d in g.eccentric.items() if d==max(g.eccentric.values())),
         "odd degree vertices":lambda:frozenset(x for x in g.v if g.degrees[x]%2)})
    if query in sets:return ret(query.replace(" ","_"),sets[query](),"set")
    if query in ("vertex of maximum outdegree","vertex of minimum outdegree","vertex of maximum indegree","vertex of minimum indegree","vertex of maximum degree","vertex of minimum degree"):
        if query.endswith(" degree") and not und:return None
        degrees=g.indegrees if "indegree" in query else g.degrees
        return ret(query.replace(" ","_"),(unique_max if "maximum" in query else unique_min)(degrees),"symbol")
    if z:=re.fullmatch(r"(?:the )?(degree|outdegree|indegree|eccentricity|weak component size|strong component size|number of reachable vertices excluding itself|number of vertices reaching it excluding itself) of "+V,query):
        op,x=z.groups()
        if x not in g.v:raise ValueError("unknown vertex")
        vals={"degree":lambda:g.degrees[x] if und else _raise(),"outdegree":lambda:g.degrees[x],
              "indegree":lambda:g.indegrees[x],"eccentricity":lambda:g.eccentric[x],
              "weak component size":lambda:len(g.dw[x]),"strong component size":lambda:sum(x in g.ds[y] for y in g.ds[x]),
              "number of reachable vertices excluding itself":lambda:len(g.ds[x])-1,
              "number of vertices reaching it excluding itself":lambda:sum(x in g.ds[y] for y in g.v if y!=x)}
        return ret(op.replace(" ","_"),vals[op]())
    if z:=re.fullmatch(r"(neighbors|successors|predecessors|reachable vertices excluding itself|vertices reaching it excluding itself|weak component|strong component) of "+V,query):
        op,x=z.groups()
        if x not in g.v:return None
        vals={"neighbors":lambda:g.adj[x] if und else _raise(),"successors":lambda:g.adj[x],"predecessors":lambda:g.rev[x],
              "reachable vertices excluding itself":lambda:set(g.ds[x])-{x},
              "vertices reaching it excluding itself":lambda:{y for y in g.v if y!=x and x in g.ds[y]},
              "weak component":lambda:set(g.dw[x]),"strong component":lambda:{y for y in g.ds[x] if x in g.ds[y]}}
        return ret(op.replace(" ","_"),frozenset(vals[op]()),"set")
    if z:=re.fullmatch(r"(?:shortest path length|unweighted distance) from "+V+" to "+V,query):
        return ret("distance",g.ds[z[1]][z[2]])
    if z:=re.fullmatch(r"(?:shortest weighted distance|minimum path weight) from "+V+" to "+V,query):
        return ret("weighted_distance",g.weighted(z[1])[z[2]])
    if z:=re.fullmatch(r"number of shortest paths from "+V+" to "+V,query):
        if z[1] not in g.v or z[2] not in g.v:return None
        return ret("shortest_path_count",g.pathcount(z[1],z[2]))
    if z:=re.fullmatch(r"number of directed paths from "+V+" to "+V,query):
        return ret("dag_path_count",g.dag_paths(z[1],z[2]))
    if z:=re.fullmatch(r"number of walks of length (\d{1,3}) from "+V+" to "+V,query):
        return ret("fixed_length_walk_count",g.walkcount(z[2],z[3],int(z[1])))
    if z:=re.fullmatch(r"number of vertices at distance (\d{1,2}) from "+V,query):
        return ret("distance_layer_size",sum(d==int(z[1]) for d in g.ds[z[2]].values()))
    if z:=re.fullmatch(r"vertices at distance (\d{1,2}) from "+V,query):
        return ret("distance_layer",frozenset(x for x,d in g.ds[z[2]].items() if d==int(z[1])),"set")
    if z:=re.fullmatch(r"(?:is "+V+r" reachable from "+V+r"|can "+V+r" reach "+V+r")",q):
        a,b=(z[2],z[1]) if z[1] else (z[3],z[4])
        if a not in g.v or b not in g.v:return None
        return ret("reachable",b in g.ds[a],"bool")
    if z:=re.fullmatch(r"are "+V+" and "+V+" in the same (weak|strong)? ?component",q):
        a,b,kind=z.groups()
        if a not in g.v or b not in g.v:return None
        if kind=="strong":y=b in g.ds[a] and a in g.ds[b]
        elif kind=="weak" or und:y=b in g.dw[a]
        else:return None
        return ret("same_"+("strong" if kind=="strong" else "weak")+"_component",y,"bool")
    if z:=re.fullmatch(r"is there an edge from "+V+" to "+V,q):
        a,b=z.groups()
        if a not in g.v or b not in g.v:return None
        return ret("adjacent",b in g.adj[a],"bool")
    if z:=re.fullmatch(r"is "+V+" an articulation vertex",q):
        if z[1] not in g.v:return None
        return ret("articulation_membership",z[1] in g.cuts,"bool")
    if z:=re.fullmatch(r"is the edge "+V+"-"+V+" a bridge",q):
        if tuple(sorted(z.groups())) not in g.edges:return None
        return ret("bridge_membership",tuple(sorted(z.groups())) in g.bridges,"bool")
    return None

def _raise():raise ValueError("wrong graph type")
def infer(question,choices,*,numeric_only=False):return safe_infer(solve,question,choices,numeric_only=numeric_only)
