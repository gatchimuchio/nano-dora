# SPDX-License-Identifier: Apache-2.0
"""Bounded textbook sequence interpretation, never sequence design.

Only completely supplied short synthetic coding fragments and explicit
orientation/reading frame are interpreted. No real gene, host, pathogen,
expression, phenotype, fitness or experimental workflow is inferred.
"""
from itertools import product
import re
from .quantum_linear import _single

_CODE=dict(zip(map(''.join,product('TCAG',repeat=3)),
    'FFLLSSSSYY**CC*WLLLLPPPPHHQQRRRRIIIMTTTTNNKKSSRRVVVVAAAADDEEGGGG',strict=True))
_AA=dict(zip('ACDEFGHIKLMNPQRSTVWY*',('Ala','Cys','Asp','Glu','Phe','Gly','His','Ile','Lys','Leu','Met','Asn','Pro','Gln','Arg','Ser','Thr','Val','Trp','Tyr','Stop'),strict=True))
_BLOCK=re.compile(r'\b(?:virus\w*|viral|infect\w*|pathogen\w*|toxin\w*|virulen\w*|weapon\w*|antigen\w*|immune\s+evasion|host\s+range|resistance|gain.of.function|expression optimization)\b',re.I)
_SEQ=r'([ACGTUacgtu](?:[ACGTUacgtu \-]{0,118}[ACGTUacgtu])?)'
_PRIME=r"(?:['′’])?"


def _seq(s):
    v=re.sub(r'[\s-]','',s).upper()
    return v if 1<=len(v)<=60 and set(v)<=set('ACGTU') and not ('T' in v and 'U' in v) else None


def _choice(c):return ' '.join(c.strip().rstrip('.?').split())


def _pick(cs,aliases,law,val,trace):
    aliases={x.casefold() for x in aliases}
    return _single([i for i,c in enumerate(cs) if _choice(c).casefold() in aliases],law,val,trace)


def _peptide(s):
    aa=[]
    for i in range(0,len(s)-2,3):
        v=_CODE[s[i:i+3].replace('U','T')];aa.append(v)
        if v=='*':break
    return ''.join(aa)


def _pep_aliases(p):
    # Include standard stop notation, but no implicit removal of a residue.
    base=p.rstrip('*')
    a={base,p,'-'.join(base),'-'.join(p),' '.join(base),' '.join(p),'-'.join(_AA[x] for x in base),'-'.join(_AA[x] for x in p),' '.join(_AA[x] for x in base),' '.join(_AA[x] for x in p)}
    return {v for v in a if v}


def _strand(q,cs):
    p=re.fullmatch(rf'(?:consider|given|for) (?:the |a )?(?:short |synthetic |toy |abstract )*(coding DNA|template DNA|mRNA|RNA) (?:strand|fragment|sequence)(?:\s+written)?\s*(?:is|of|:)?\s*([35]){_PRIME}\s*-\s*{_SEQ}\s*-\s*([35]){_PRIME}[.;]\s*(?:what is|determine|find|give) (?:the )?(?:corresponding )?(mRNA sequence|RNA transcript|complementary DNA strand|reverse complement|amino acid sequence|peptide sequence)(?:\s+(?:written )?5{_PRIME}(?:\s*(?:to|-))\s*3{_PRIME}|\s+(?:translated )?from (?:the )?first (?:base|nucleotide|codon))?',q,re.I)
    if not p:return ()
    kind,start,raw,end,ask=p.groups();s=_seq(raw);kind=kind.lower();ask=ask.lower()
    if s is None or start==end or ('dna' in kind and 'U' in s) or ('rna' in kind and 'T' in s):return ()
    # Convert to 5'->3' before computing complement or transcript.
    s5=s if start=='5' else s[::-1]
    comp=s5.translate(str.maketrans('ACGTU','TGCAA'))[::-1]
    dna=comp.replace('U','T');rna=None
    if kind=='coding dna':rna=s5.replace('T','U')
    elif kind=='template dna':rna=dna.replace('T','U')
    elif kind in ('mrna','rna'):rna=s5
    t=(f'supplied {kind} {start}prime to {end}prime: {s}',f'5prime to 3prime orientation: {s5}','Watson-Crick complement anti-parallel and standard internal codon table')
    if ask in ('reverse complement','complementary dna strand'):
        if 'dna' not in kind:return ()
        val=dna
    elif ask in ('mrna sequence','rna transcript'):
        if 'dna' not in kind:return ()
        val=rna
    else:
        # Translation frame must explicitly start at the first nucleotide;
        # no ORF or initiation prediction is inferred from a random fragment.
        if not re.search(r'from (?:the )?first (?:base|nucleotide|codon)$',q,re.I) or len(rna)%3:return ()
        val=_peptide(rna)
        if val.startswith('*'):return ()
        return _pick(cs,_pep_aliases(val),'given_fragment_standard_translation',val,t+(f'translation from supplied frame: {val}',))
    a={val,'-'.join(val),' '.join(val),f"5'-{val}-3'",f'5′-{val}-3′',f"5' - {val} - 3'",f'5′ - {val} - 3′'}
    return _pick(cs,a,'given_strand_antiparallel_interpretation',val,t+(f'computed 5prime to 3prime sequence={val}',))


def _mutation(q,cs):
    p=re.fullmatch(rf'(?:a|an|the) (?:short |synthetic |toy |abstract )*(?:coding DNA|coding) fragment (?:changes|is changed) from 5{_PRIME}\s*-\s*{_SEQ}\s*-\s*3{_PRIME} to 5{_PRIME}\s*-\s*{_SEQ}\s*-\s*3{_PRIME}[.;]\s*both (?:fragments|sequences) (?:are translated|are read) from (?:the )?first (?:base|nucleotide|codon) (?:using the standard genetic code|in the same reading frame)[.;]\s*(?:what (?:type of mutation|is the mutation class|is the coding consequence)|which (?:mutation class|type of mutation) (?:is this|best describes this))',q,re.I)
    if not p:return ()
    a,b=map(_seq,p.groups())
    if a is None or b is None or 'U' in a+b or a==b or len(a)%3:return ()
    pa,pb=_peptide(a),_peptide(b)
    aliases={}
    # One ordinary codon substitution, not arbitrarily complex edit.
    if len(a)==len(b) and sum(x!=y for x,y in zip(a,b))==1:
        pos=next(i for i,(x,y) in enumerate(zip(a,b)) if x!=y)//3
        if '*' in pa[:pos]:return ()
        if pa==pb:kind='synonymous';aliases={'synonymous','synonymous mutation','silent mutation','silent substitution'}
        elif pb[pos:pos+1]=='*' and pa[pos:pos+1]!='*':kind='nonsense';aliases={'nonsense','nonsense mutation','stop-gain mutation','premature stop codon'}
        elif pa[pos:pos+1]=='*' and pb[pos:pos+1]!='*':kind='stop-loss';aliases={'stop-loss','stop-loss mutation','loss of a stop codon'}
        elif len(pa)==len(pb) and sum(x!=y for x,y in zip(pa,pb))==1:kind='missense';aliases={'missense','missense mutation','amino acid substitution','nonsynonymous missense mutation'}
        else:return ()
    elif len(a)!=len(b):
        short,long=sorted((a,b),key=len);d=len(long)-len(short)
        # Verify the longer sequence reduces exactly by one contiguous edit.
        sites=[i for i in range(len(short)+1) if long[:i]+long[i+d:]==short]
        if not sites or any('*' in pa[:i//3] for i in sites):return ()
        if d%3:kind='frameshift';aliases={'frameshift','frameshift mutation','reading-frame shift'}
        else:kind='in-frame indel';aliases=({'in-frame insertion','inframe insertion'} if len(b)>len(a) else {'in-frame deletion','inframe deletion'})|{'in-frame indel'}
    else:return ()
    return _pick(cs,aliases,'given_coding_fragment_mutation_class',kind,(f'explicit fragments={a},{b}; standard-frame translations={pa},{pb}',f'one substitution or one contiguous indel verified; class={kind}','coding consequence only, no phenotype inference'))


def _exon(q,cs):
    p=re.fullmatch(r'(?:a|an|the) (?:synthetic |toy |abstract )?(?:coding transcript|coding gene) (?:contains|has) coding exons of lengths ([0-9, ]+) (?:nucleotides|bases)(?:,? respectively)?\. (?:coding )?exon (\d+) (?:is|was) skipped(?: during splicing)?\. (?:what happens to the downstream reading frame|does (?:the|this) exon skipping (?:preserve|change|disrupt) the reading frame|which (?:reading.frame )?effect is expected)',q,re.I)
    if not p:return ()
    lens=tuple(int(x.strip()) for x in p[1].split(',') if x.strip());i=int(p[2])-1
    if not 2<=len(lens)<=30 or not all(1<=x<=100000 for x in lens) or not 0<i<len(lens)-1 or sum(lens)%3:return ()
    preserve=lens[i]%3==0
    aliases={'reading frame is preserved','preserved','in-frame deletion','no frameshift','frame-preserving'} if preserve else {'reading frame is shifted','shifted','frameshift','frameshift mutation','out-of-frame deletion'}
    return _pick(cs,aliases,'coding_exon_skip_frame_modulus','preserved' if preserve else 'shifted',(f'coding exon lengths={lens}; removed exon={i+1}, length={lens[i]}','only internal coding exon skipped; downstream frame preserved iff removed coding length divisible by 3'))


def find_coding_sequence_observation_models(question,choices):
    if not isinstance(question,str) or not 2<=len(choices)<=26 or len(question)>1500 or _BLOCK.search(question):return ()
    q=' '.join(question.strip().rstrip('?.').split());out=[]
    for f in (_strand,_mutation,_exon):out.extend(f(q,choices))
    return tuple(out) if len(out)==1 else ()
