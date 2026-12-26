# SPDX-License-Identifier: Apache-2.0
"""Active/passive alternation retaining agent, patient, tense and polarity."""
import re
from mmlu_model_support import clean
# Lemma, present third person, past, past participle. Only declared
# transitive uses are transformed. No inference on verb meaning.
ROWS=(
("write","writes","wrote","written"),("read","reads","read","read"),("see","sees","saw","seen"),("take","takes","took","taken"),("give","gives","gave","given"),("make","makes","made","made"),("build","builds","built","built"),("send","sends","sent","sent"),("find","finds","found","found"),("choose","chooses","chose","chosen"),("buy","buys","bought","bought"),("sell","sells","sold","sold"),("teach","teaches","taught","taught"),("catch","catches","caught","caught"),("break","breaks","broke","broken"),("draw","draws","drew","drawn"),("hold","holds","held","held"),("bring","brings","brought","brought"),("keep","keeps","kept","kept"),("show","shows","showed","shown"),
("approve","approves","approved","approved"),("reject","rejects","rejected","rejected"),("measure","measures","measured","measured"),("examine","examines","examined","examined"),("publish","publishes","published","published"),("record","records","recorded","recorded"),("open","opens","opened","opened"),("close","closes","closed","closed"),("deliver","delivers","delivered","delivered"),("collect","collects","collected","collected"),("test","tests","tested","tested"),("design","designs","designed","designed"),("observe","observes","observed","observed"),("repair","repairs","repaired","repaired"),("move","moves","moved","moved"),("prepare","prepares","prepared","prepared"),("calculate","calculates","calculated","calculated"))
BASE={r[0]:r for r in ROWS};PART={r[3]:r[0] for r in ROWS}
PRON={"i":"me","he":"him","she":"her","we":"us","they":"them","you":"you","it":"it"}
RP={v:k for k,v in PRON.items()}
NP=r"[a-z][a-z0-9'-]*(?: [a-z][a-z0-9'-]*){0,5}"
def valid_np(s):
    return re.fullmatch(NP,s) and not re.search(r"\b(?:not|never|if|when|by|and|or|was|were|is|are|will|has|have|had|does|did)\b",s)
def person(n):
    if n in ("i","me"):return "first"
    if n in ("they","them","we","us","you"):return "plural"
    if n in ("he","him","she","her","it"):return "singular"
    # Only explicit determiner or regular unambiguous plural heads.
    if n.startswith(("a ","an ","each ","every ","this ","that ")):return "singular"
    if n.startswith(("these ","those ","many ","several ")):return "plural"
    if n.split()[-1] in ("people","children","men","women","mice","teeth"):return "plural"
    if n.startswith("the "):
        k=n.split()[-1]
        return "plural" if k.endswith("s") and not k.endswith(("ss","us","is")) else "singular"
    return "unknown"
def parse_active(s):
    for lemma,sg,past,part in ROWS:
        forms=((rf"(.+?) (will|can|must) (not )?{lemma} (.+)","modal"),
               (rf"(.+?) (did|does|do) not {lemma} (.+)","neg"),
               (rf"(.+?) (has|have|had) (not )?{part} (.+)","perfect"),
               (rf"(.+?) ({sg}|{past}|{lemma}) (.+)","simple"))
        for pat,kind in forms:
            m=re.fullmatch(pat,s)
            if not m:continue
            a,b=m[1],m[len(m.groups())]
            if not valid_np(a) or not valid_np(b):continue
            v=m[2];p=person(a)
            if kind=="modal":tense=v;neg=bool(m[3])
            elif kind=="neg":
                if v=="does" and p=="plural" or v=="do" and p=="singular":continue
                tense="past" if v=="did" else "present";neg=True
            elif kind=="perfect":
                if v=="has" and p=="plural" or v=="have" and p=="singular":continue
                tense="past perfect" if v=="had" else "present perfect";neg=bool(m[3])
            else:
                if v==past and v==lemma:continue
                if v==sg and p=="plural" or v==lemma and p=="singular":continue
                tense="past" if v==past else "present";neg=False
            yield (RP.get(a,a),RP.get(b,b),lemma,tense,neg)
def parse_passive(s):
    for part,lemma in PART.items():
        forms=((rf"(.+?) (will|can|must) (not )?be {part} by (.+)","modal"),
               (rf"(.+?) (has|have|had) (not )?been {part} by (.+)","perfect"),
               (rf"(.+?) (is|am|are|was|were) (not )?{part} by (.+)","simple"))
        for pat,kind in forms:
            m=re.fullmatch(pat,s)
            if not m:continue
            b,v,neg,a=m.groups()
            if not valid_np(a) or not valid_np(b):continue
            p=person(b)
            if kind=="modal":tense=v
            elif kind=="perfect":
                if p=="plural" and v=="has" or p=="singular" and v=="have":continue
                tense="past perfect" if v=="had" else "present perfect"
            else:
                if p=="plural" and v in ("is","was","am") or p=="singular" and v in ("are","were","am") or p=="first" and v not in ("am","was"):continue
                tense="past" if v in ("was","were") else "present"
            yield (RP.get(a,a),RP.get(b,b),lemma,tense,bool(neg))
def infer(q,choices):
    q=clean(q)
    m=re.fullmatch(r"(?:change|convert|transform|rewrite) (?:the following sentence )?(?:into|to) (?:the )?(active|passive) voice\s*:\s*(.+)",q)
    if not m:m=re.fullmatch(r"which(?: of the following)?(?: sentence)? (?:is|gives|represents) (?:the )?(active|passive)(?: voice| form| voice form) of\s*[: ]\s*(.+)",q)
    if not m:return None
    dest,source=(parse_passive,parse_active) if m[1]=="passive" else (parse_active,parse_passive)
    raw=m[2].strip(" '\"");fs=set(source(raw))
    if len(fs)!=1:return None
    f=next(iter(fs));hits=[i for i,c in enumerate(choices) if set(dest(clean(c)))=={f}]
    if len(hits)==1:return hits[0],"r30_voice_argument_preservation",repr(f),clean(choices[hits[0]])
    return None
