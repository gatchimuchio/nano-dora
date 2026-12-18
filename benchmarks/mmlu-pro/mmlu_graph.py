"""Bounded MMLU-Pro graph proposals on explicit English inputs only.

For simple undirected unweighted graphs, solve the optimization problem before
testing any offered witness. A tie between options is not a license to select a
particular optimal witness. Closed-form counts use separate, complete grammars.
No graph identity, benchmark metadata, or fallback decision is needed here.
"""

from __future__ import annotations

import re
from collections import deque
from functools import lru_cache

Result = tuple[int, str, str, str]
Edges = tuple[tuple[int, int], ...]
_ID = r"[0-9]{1,6}"
_PAIR = rf"{_ID} *, *{_ID}"
_EDGE = rf"(?:<{_PAIR}>|\({_PAIR}\))"
_GRAPH = re.compile(
    r"(?:(?:let|given|consider) )?(?:an? |the )?(?:simple )?(?:unweighted )?"
    r"undirected graph (?P<name>[a-z]) (?:with|has) (?:the )?edges? (?:e *= *)?"
    rf"\{{ *(?P<edges>{_EDGE}(?: *, *{_EDGE})*) *\}}"
    r"(?:, (?:which|where) <(?P<u>[a-z]) *, *(?P<v>[a-z])> (?:represents?|means?) "
    r"(?:that )?node (?P=u) is connected to node (?P=v))?[.,:] (?P<ask>.+)"
)
_COVER = re.compile(
    r"(?:what is|find|give) (?:a|the) (?P<size>size of (?:a|the) )?"
    r"minimum vertex cover(?: (?:of|for) (?P<name>[a-z]))?"
    rf"(?: (?:if (?:vertex )?(?P<required>{_ID}) is (?:one of|in) (?:the )?vertex cover"
    rf"|containing (?:vertex )?(?P<included>{_ID})))?[?.]?"
    r"(?: represent the vertex cover (?:in|as) a list(?P<sorted> (?:of|in) ascending order)?\.?)?"
)
_PATH = re.compile(
    r"(?:what is|find|give) (?:a|the) (?P<size>length of (?:a|the) )?"
    rf"shortest path from (?:(?:node|vertex) )?(?P<src>{_ID}) "
    rf"to (?:(?:node|vertex) )?(?P<dst>{_ID})[?.]?"
    r"(?: represent the path as a list\.?)?"
)
_LIST = re.compile(rf"\[\s*(?:{_ID}(?:\s*,\s*{_ID})*)?\s*\]")


def _cover_size(edges: Edges, required: int | None) -> int:
    """Branch on an uncovered edge. Every cover must take at least one endpoint."""
    incident = {}
    for i, edge in enumerate(edges):
        for v in edge:
            incident[v] = incident.get(v, 0) | (1 << i)

    @lru_cache(maxsize=None)
    def minimum(uncovered: int) -> int:
        if not uncovered:
            return 0
        u, v = edges[uncovered.bit_length() - 1]
        return 1 + min(minimum(uncovered & ~incident[u]), minimum(uncovered & ~incident[v]))

    all_edges = (1 << len(edges)) - 1
    if required is not None:
        return 1 + minimum(all_edges & ~incident[required])
    return minimum(all_edges)


def _distance(edges: Edges, src: int, dst: int) -> int | None:
    neighbors = {}
    for u, v in edges:
        neighbors.setdefault(u, set()).add(v)
        neighbors.setdefault(v, set()).add(u)
    if src not in neighbors or dst not in neighbors:
        return None
    queue = deque([src])
    distance = {src: 0}
    while queue:
        u = queue.popleft()
        if u == dst:
            return distance[u]
        for v in neighbors[u]:
            if v not in distance:
                distance[v] = distance[u] + 1
                queue.append(v)
    return None


def _number(choices: tuple[str, ...], rule: str, expression: str, value: int) -> Result | None:
    if not all(re.fullmatch(r"[0-9]{1,256}", c) for c in choices):
        return None
    numbers = [int(c) for c in choices]
    if numbers.count(value) == 1:
        return numbers.index(value), rule, expression, str(value)
    return None


def _explicit(graph: re.Match, choices: tuple[str, ...]) -> Result | None:
    pairs = re.findall(rf"({_ID}) *, *({_ID})", graph["edges"])
    if len(pairs) > 128 or (graph["u"] is not None and graph["u"] == graph["v"]):
        return None
    edges = tuple(sorted({tuple(sorted((int(u), int(v)))) for u, v in pairs}))
    if any(u == v for u, v in edges):
        return None
    cover = _COVER.fullmatch(graph["ask"])
    path = _PATH.fullmatch(graph["ask"])
    if cover:
        vertices = {v for edge in edges for v in edge}
        # At most 2**18 subsets. Edge masks coalesce equivalent subproblems.
        if len(vertices) > 18 or cover["name"] not in (None, graph["name"]):
            return None
        raw = cover["required"] or cover["included"]
        required = int(raw) if raw is not None else None
        if required is not None and required not in vertices:
            return None
        optimum = _cover_size(edges, required)
        rule = "graph_minimum_vertex_cover"
        expression = f"edge branching, required={required}, size={optimum}"

        def valid(items):
            selected = set(items)
            return (len(items) == len(selected) == optimum
                    and (not cover["sorted"] or items == sorted(items))
                    and (required is None or required in selected)
                    and all(u in selected or v in selected for u, v in edges))

    elif path:
        src, dst = int(path["src"]), int(path["dst"])
        optimum = _distance(edges, src, dst)
        if optimum is None:
            return None
        rule = "graph_shortest_path"
        expression = f"BFS({src},{dst}), distance={optimum}"

        def valid(items):
            return (len(items) == optimum + 1 and items[0] == src and items[-1] == dst
                    and all((min(u, v), max(u, v)) in edges for u, v in zip(items, items[1:])))

    else:
        return None

    if (cover or path)["size"]:
        if "represent" in graph["ask"]:
            return None
        return _number(choices, rule + "_size", expression, optimum)
    if not all(_LIST.fullmatch(c) for c in choices):
        return None
    lists = [[int(v) for v in re.findall(_ID, c)] for c in choices]
    hits = [i for i, items in enumerate(lists) if valid(items)]
    if len(hits) != 1:
        return None
    return hits[0], rule, expression, str(lists[hits[0]])


def _count(q: str, choices: tuple[str, ...]) -> Result | None:
    count = r"(?:what(?:'s| is) the number of|how many)"
    n = r"([1-9][0-9]?)"
    if m := re.fullmatch(rf"{count} (?:labell?ed trees (?:are there )?on {n} vertices|"
                         rf"trees (?:are there )?on {n} labell?ed vertices)\??", q):
        v = int(m[1] or m[2])
        return _number(choices, "graph_labeled_trees", f"{v}^({v}-2)", 1 if v == 1 else v ** (v - 2))
    if m := re.fullmatch(rf"{count} labell?ed rooted forests (?:are there )?on {n} vertices\??", q):
        # The new vertex links the designated root of each component.
        v = int(m[1])
        return _number(choices, "graph_rooted_forests", f"({v}+1)^({v}-1)", (v + 1) ** (v - 1))
    if m := re.fullmatch(rf"{count} labell?ed forests (?:are there )?on {n} vertices with {n} "
                         r"(?:connected )?components,? such that vertices ([0-9]+(?: *, *[0-9]+)*) "
                         r"(?:all )?belong to different (?:connected )?components\??", q):
        v, k = int(m[1]), int(m[2])
        labels = m[3].split(",")
        if k > v or len(labels) != k or any(len(x.strip()) > 6 for x in labels):
            return None
        if len(set(map(int, labels))) != k:
            return None
        # Rooted-forest form of Cayley's formula for k prescribed roots.
        return _number(choices, "graph_separated_roots", f"{k}*{v}^({v}-{k}-1)",
                       1 if k == v else k * v ** (v - k - 1))
    if m := re.fullmatch(r"what(?:'s| is) the maximum number of edges in a simple "
                         rf"(triangle[ -]free )?planar graph with {n} vertices\??", q):
        v = int(m[2])
        a = 2 if m[1] else 3
        if v >= 3:
            return _number(choices, "graph_planar_edge_bound", f"{a}*({v}-2)", a * (v - 2))
    if m := re.fullmatch(r"(?:a (?:discrete )?graph is complete if there is an edge "
                         r"connecting (?:any|every) pair of vertices\. )?"
                         rf"how many edges does a complete graph with {n} vertices have\??", q):
        v = int(m[1])
        return _number(choices, "graph_complete_edges", f"{v}*({v}-1)/2", v * (v - 1) // 2)
    if m := re.fullmatch(rf"in how many ways can we colou?r a (?:cycle|loop) of {n} vertices "
                         rf"with {n} colou?rs such that no two adjacent vertices have the same colou?r\??", q):
        v, k = int(m[1]), int(m[2])
        if v >= 3:
            return _number(choices, "graph_cycle_coloring", f"({k}-1)^{v}+(-1)^{v}*({k}-1)",
                           (k - 1) ** v + (-1) ** v * (k - 1))
    return None


def infer(question: str, choices: tuple[str, ...]) -> Result | None:
    if not isinstance(question, str) or len(question) > 4096:
        return None
    if not isinstance(choices, tuple) or not 2 <= len(choices) <= 64:
        return None
    if any(not isinstance(c, str) or len(c) > 1024 for c in choices):
        return None
    q = " ".join(question.lower().split())
    options = tuple(c.strip() for c in choices)
    graph = _GRAPH.fullmatch(q)
    return _explicit(graph, options) if graph else _count(q, options)
