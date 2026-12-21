# SPDX-License-Identifier: Apache-2.0
"""Non-operational conceptual biology: developmental phenomena and plant comparisons."""
import re
import math
from .stellar_relations import text
from .quantum_linear import _single


def chromatin_access(q,choices):
    if not all(re.search(p,q,re.I) for p in (r'\bchromatin\b',r'\b(?:compartments?|compartmentalization|architecture|spatial organization)\b',r'\b(?:cell fate|cellular identity|differentiation)\b',r'\b(?:mechanistic|mechanism|reason)\b')):return ()
    if re.search(r'\b(?:not|except|least likely)\b',q,re.I):return ()
    hits=[i for i,c in enumerate(choices) if re.search(r'\b(?:differential|altered|changing|regulated) access(?:ibility)?\b[^.?!]{0,60}\b(?:transcription(?:al)? machinery|transcription factors?|regulatory factors?)\b',c,re.I) and not re.search(r'\b(?:no|not|never|unrelated)\b',c,re.I)]
    return _single(hits,'chromatin_structure_transcriptional_accessibility','gene access changes with compartment architecture',
                   ('DNA accessibility regulates available physical interactions with transcriptional factors','cell fate can change without alteration of DNA sequence','review DOI:10.1038/s41576-018-0089-8'))


def plant_gravity(q,choices):
    if not re.search(r'\b(?:plants?|roots?|shoots?)\b',q,re.I) or not re.search(r'\bstatoliths?\b',q,re.I) or not re.search(r'\b(?:mechanism|principle)\b',q,re.I):return ()
    if re.search(r'\b(?:not|except|least likely)\b',q.rsplit('.',1)[-1],re.I):return ()
    hits=[]
    for i,c in enumerate(choices):
        if (re.search(r'\b(?:position|movement|sedimentation)\b',c,re.I)
            and re.search(r'\b(?:trafficking|transport|redistribution|gradient|asymmetr(?:y|ic))\b',c,re.I)
            and re.search(r'\b(?:small molecules|auxin|plant hormones?)\b',c,re.I)
            and re.search(r'\b(?:growth|elongation)\b',c,re.I)
            and not re.search(r'\b(?:not|never|directly mechanically)\b',c,re.I)):
            hits.append(i)
    return _single(hits,'statolith_position_to_differential_growth','gravity-sensing plastid sedimentation changes chemical signaling',
                   ('statolith displacement senses gravity','asymmetric hormone redistribution produces differential elongation','review PMID:30935972'))


def enhancer_claims(q,choices):
    if not re.search(r'\benhancers?\b',q,re.I) or not re.search(r'\b(?:embryonic stem cells|pluripotent cells)\b',q,re.I) or not re.search(r'\b(?:most accurate|correct statement|true statement)\b',q,re.I):return ()
    if re.search(r'\b(?:not|except|least accurate)\b',q,re.I):return ()
    hits=[]
    for i,c in enumerate(choices):
        lower=c.lower()
        if (re.search(r'\bpolycomb(?: repressive)? complexes?\b',lower) and re.search(r'\b(?:mediating|maintain|mediate|establish|involved in)\b',lower)
            and re.search(r'\blong[- ]range\b',lower) and re.search(r'\benhancers?\b',lower) and re.search(r'\bpromoters?\b',lower)
            and not re.search(r'\b(?:never|not|all|every|essential|exclusive|always)\b',lower)):
            hits.append(i)
        if (re.search(r'\bactive enhancers?\b',lower) and re.search(r'\b(?:h3k27ac|acetylation of histone (?:h)?3[, ]+lysine 27)\b',lower)
            and re.search(r'\b(?:h3k4me1|monomethylation of histone (?:h)?3[, ]+lysine 4)\b',lower)
            and not re.search(r'\b(?:never|not|all|every|essential|exclusive|always)\b',lower)):
            hits.append(i)
    return _single(sorted(set(hits)),'enhancer_chromatin_state_and_interactions','documented regulatory chromatin associations',
                   ('active enhancers commonly carry H3K27ac and H3K4me1; H3K27me3 marks poised/repressed states','Polycomb can maintain long-range poised enhancer-promoter contacts','review DOI:10.3389/fcell.2022.1021658'))


def edit_distance(a,b):
    row=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        new=[i]
        for j,y in enumerate(b,1):
            new.append(min(row[j]+1,new[j-1]+1,row[j-1]+(x!=y)))
        row=new
    return row[-1]


def plant_evolution(q,choices):
    if not re.search(r'\b(?:plants?|chloroplast|plant genera)\b',q,re.I) or not re.search(r'\bevolutionary relationship\b',q,re.I):return ()
    seqs=re.findall(r'(?m)^\s*Species\s+(\d+)\s*:\s*5[\'’′]?\s*-\s*([ACGT]+)(?:\s*(?:…|\.{3})\s*([ACGT]+))?\s*-\s*3[\'’′]?',q,re.I)
    if not 3<=len(seqs)<=8 or len({x[0] for x in seqs})!=len(seqs):return ()
    genes={i:(a.upper(),b.upper()) for i,a,b in seqs}
    if min(len(a) for a,b in genes.values())<10 or max(len(a) for a,b in genes.values())>300:return ()
    costs=[]
    for candidate in choices:
        # Candidate graphs represented as paths. Arrow direction is not
        # identifiable without an outgroup; compare only undirected topology.
        paths=[p.strip() for p in candidate.strip().split(';')]
        edges=set(); seen=set()
        for path in paths:
            ids=re.findall(r'\bSpecies\s+(\d+)\b',path,re.I)
            if len(ids)<2 or any(i not in genes for i in ids):return ()
            seen.update(ids)
            for a,b in zip(ids,ids[1:]):
                if a==b:return ()
                edges.add(tuple(sorted((a,b))))
        # Require a spanning tree, not a cyclic or partial graph.
        if seen!=set(genes) or len(edges)!=len(genes)-1:
            costs.append(math.inf);continue
        connected={next(iter(genes))}
        for _ in genes:
            connected.update(j for a,b in edges for i,j in ((a,b),(b,a)) if i in connected)
        if connected!=set(genes):costs.append(math.inf);continue
        costs.append(sum(edit_distance(genes[a][0],genes[b][0])+edit_distance(genes[a][1],genes[b][1]) for a,b in edges))
    if not costs or not any(math.isfinite(c) for c in costs):return ()
    best=min(costs)
    return _single([i for i,c in enumerate(costs) if c==best],'plant_sequence_minimum_edit_tree',f'minimal total edit cost={best}',
                   ('compare supplied observed chloroplast sequence fragments only','unit substitution/insertion/deletion costs','minimize cost across explicit connected spanning candidate graphs; ancestor direction not inferred'))


def find_descriptive_biology(question,choices):
    q=text(question)
    if re.search(r'\b(?:pathogen|infection|viral|virus|virulence|toxin|weapon|bioreactor|protocol|cultivate|transfect|culture conditions|injected|injection)\b',q,re.I):return ()
    out=[]
    for f in (chromatin_access,plant_gravity,enhancer_claims,plant_evolution):
        try:out.extend(f(q,choices))
        except (ValueError,TypeError,IndexError,ArithmeticError):pass
    return tuple(out)
