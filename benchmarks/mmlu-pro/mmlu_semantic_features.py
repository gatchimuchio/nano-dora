# SPDX-License-Identifier: Apache-2.0
"""Conservative morphological equivalence for declared semantic features."""
from functools import lru_cache
import mmlu_regex_cache as re
from mmlu_model_support import clean

# Only grammatical inflections, never broad topical synonyms.
_VERBS={
 "increase":("increases","increased","increasing"),"decrease":("decreases","decreased","decreasing"),
 "reduce":("reduces","reduced","reducing"),"produce":("produces","produced","producing"),
 "generate":("generates","generated","generating"),"move":("moves","moved","moving"),
 "form":("forms","formed","forming"),"react":("reacts","reacted","reacting"),
 "combine":("combines","combined","combining"),"develop":("develops","developed","developing"),
 "change":("changes","changed","changing"),"occur":("occurs","occurred","occurring"),
 "learn":("learns","learned","learning"),"convert":("converts","converted","converting"),
 "create":("creates","created","creating"),"transport":("transports","transported","transporting"),
 "contain":("contains","contained","containing"),"absorb":("absorbs","absorbed","absorbing"),
 "attach":("attaches","attached","attaching"),"transfer":("transfers","transferred","transferring"),
 "release":("releases","released","releasing"),"store":("stores","stored","storing"),
 "require":("requires","required","requiring"),"prevent":("prevents","prevented","preventing"),
 "regulate":("regulates","regulated","regulating"),"remove":("removes","removed","removing"),
 "separate":("separates","separated","separating"),"measure":("measures","measured","measuring"),
 "divide":("divides","divided","dividing"),"multiply":("multiplies","multiplied","multiplying"),
 "allocate":("allocates","allocated","allocating"),"report":("reports","reported","reporting"),
 "select":("selects","selected","selecting"),"evaluate":("evaluates","evaluated","evaluating"),
 "assess":("assesses","assessed","assessing"),"observe":("observes","observed","observing"),
 "identify":("identifies","identified","identifying"),"adapt":("adapts","adapted","adapting"),
 "support":("supports","supported","supporting"),"withdraw":("withdraws","withdrew","withdrawn","withdrawing"),
 "maintain":("maintains","maintained","maintaining"),"respond":("responds","responded","responding"),
 "perform":("performs","performed","performing"),"use":("uses","used","using"),
 "have":("has","had","having"),"be":("is","are","was","were","been","being"),
}
_WORD={v:k for k,vs in _VERBS.items() for v in (k,*vs)}
_IRREGULAR={"children":"child","people":"person","men":"man","women":"woman","mice":"mouse","teeth":"tooth","feet":"foot","indices":"index","matrices":"matrix","criteria":"criterion","phenomena":"phenomenon","bacteria":"bacterium","nuclei":"nucleus","vertebrae":"vertebra"}
def _word(w):
    if w in _WORD:return _WORD[w]
    if w in _IRREGULAR:return _IRREGULAR[w]
    if len(w)>5 and w.endswith("ies"):return w[:-3]+"y"
    if len(w)>5 and w.endswith(("sses","shes","ches","xes","zes")):return w[:-2]
    if len(w)>4 and w.endswith("s") and not w.endswith(("ss","us","is","ous")):return w[:-1]
    return w

def text_tokens(text):
    s=clean(text).replace("’","'").replace("–","-").replace("—","-")
    tokens=re.findall(r"[a-z0-9]+(?:['-][a-z0-9]+)*|[%+<>=/.-]",s)
    return tuple(_word(x) for x in tokens if x not in ("a","an","the"))

@lru_cache(maxsize=16384)
def phrase_tokens(phrase):
    return text_tokens(phrase)

def phrase_spans(tokens,pattern):
    n=len(pattern)
    if n and n<=len(tokens):
        return tuple((i,i+n) for i in range(len(tokens)-n+1) if tokens[i:i+n]==pattern)
    return ()

_BLOCK={"not","never","no","none","neither","nor","except","incorrect","false","unless","without","hypothetically","unlikely","cannot","can't","doesn't","don't","didn't","isn't","aren't","wasn't","weren't"}
def _unsafe(text):
    return re.search(r"\b(?:rather than|in contrast|on the other hand|another person|another group|whereas|however|would have|could have|might have|if instead|but not)\b",clean(text)) is not None

def equivalent(text,phrase):
    return text_tokens(text)==phrase_tokens(phrase)

def prepare(text):
    if not isinstance(text,str) or len(text)>1800 or _unsafe(text):return None
    t=text_tokens(text)
    if not t or len(t)>320:return None
    return t,frozenset(t)

def witness(text, concept, *, full=True, prepared=None):
    """Disjoint grammatical feature matches without topical similarity."""
    data=prepared if prepared is not None else prepare(text)
    if data is None:return None
    t,token_set=data
    groups=[]
    for group in concept.criteria:
        candidates=[]
        for phrase in sorted(group,key=len,reverse=True):
            p=phrase_tokens(phrase)
            if p and set(p)<=token_set:
                candidates.extend((a,b,phrase) for a,b in phrase_spans(t,p))
        if not candidates and full:return None
        if candidates:groups.append(tuple(candidates))
    if not groups:return None
    used=set();hits=[]
    for group in sorted(groups,key=len):
        selected=next(((a,b,p) for a,b,p in group if not used.intersection(range(a,b))),None)
        if selected is None:
            if full:return None
            continue
        a,b,p=selected;used.update(range(a,b));hits.append(p)
    if full and len(hits)!=len(concept.criteria):return None
    if any(v in _BLOCK and i not in used for i,v in enumerate(t)):return None
    return tuple(sorted(hits)) if hits else None
