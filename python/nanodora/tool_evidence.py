# SPDX-License-Identifier: Apache-2.0
"""Independent evidence for decisions about a closed tool contract.

This module does not execute tools or predict an answer from lexical scores.
A positive request ledger must bind its arguments. An unavailable-operation
certificate must exclude *every* declared operation using an explicit action
class, not a missing topic word. Unknown or generic tool descriptions prevent
a negative capability conclusion.
"""
import re

from .schema_request_ledger import assess as request_ledger

# Operation grammar. These are conservative classes for declared effects;
# they do not encode particular services, tools, or world facts.
_GROUPS={
    "read":("read","retrieve","fetch","get","list","search","find","look up","view","show","display","check","inspect","query","browse","locate"),
    "compute":("calculate","compute","evaluate","determine","sort","count","convert"),
    "create":("create","add","register","insert","establish","generate"),
    "modify":("update","modify","edit","change","adjust","rename","replace","configure"),
    "remove":("delete","remove","erase","destroy","cancel","withdraw"),
    "archive":("archive","unarchive"),
    "reserve":("reserve","book","schedule","reschedule"),
    "send":("send","submit","deliver","publish","share","post","email","notify"),
    "transaction":("pay","transfer","purchase","buy","order","refund"),
    "enable":("enable","activate","turn on","connect","attach","link","start","launch"),
    "disable":("disable","deactivate","turn off","disconnect","detach","unlink","stop","terminate"),
    "import":("upload","import","ingest"),
    "export":("download","export"),
    "media":("play","stream","record","broadcast"),
    "move":("move","relocate","copy","duplicate"),
}
# Broad verbs may express several effects. They cannot support a negative
# certificate unless all of their plausible classes are incompatible.
_AMBIG={
    "set":("create","modify","enable","disable","reserve"),
    "save":("create","modify","archive","export"),
    "restore":("create","modify","archive","enable","import"),
    "order":("transaction","compute","modify"),
    "record":("media","create"),
    "transfer":("transaction","move","send","export","import"),
    "share":("send","read"),
    "manage":tuple(_GROUPS),
    "manipulate":tuple(_GROUPS),
    "automate":tuple(_GROUPS),
    "process":tuple(_GROUPS),
    "execute":tuple(_GROUPS),
    "perform":tuple(_GROUPS),
    "run":tuple(_GROUPS),
    "use":tuple(_GROUPS),
}
_OPERATIONS={v:(k,) for k,vs in _GROUPS.items() for v in vs}
_OPERATIONS.update(_AMBIG)
_GENERIC=re.compile(r"\b(?:arbitrary|general purpose|any action|any operation|"
                    r"command line|shell|scripting|script|execute code|http request|"
                    r"workflow engine|automation agent|operate on any|perform any|"
                    r"proxy|forward requests)\b",re.I)

def _forms(verb):
    words=verb.split()
    a=words[0]
    end=(" "+" ".join(words[1:])) if len(words)>1 else ""
    plural=(a[:-1]+"ies" if a.endswith("y") and len(a)>1 and a[-2] not in "aeiou" else
            a+"es" if a.endswith(("ch","sh","x","s","z","o")) else a+"s")
    past=(a+"d" if a.endswith("e") else a[:-1]+"ied" if a.endswith("y") and len(a)>1 and a[-2] not in "aeiou" else a+"ed")
    gerund=(a[:-1]+"ing" if a.endswith("e") and not a.endswith("ee") else a+"ing")
    return {verb,plural+end,past+end,gerund+end}

_FORMS={}
for _v,_k in _OPERATIONS.items():
    for _f in _forms(_v):
        _FORMS.setdefault(_f,set()).update(_k)
# Common irregular finite forms; do not infer inflections of names.
for _f,_v in (("sent","send"),("bought","buy"),("paid","pay"),("found","find"),
              ("wrote","create"),("written","create"),("read","read"),
              ("running","run"),("stopping","stop"),("getting","get"),("setting","set")):
    _FORMS.setdefault(_f,set()).update(_OPERATIONS[_v])

def _alt(items):
    return "|".join(re.escape(x) for x in sorted(items,key=lambda x:(-len(x),x)))

_SCAN=re.compile(r"(?<!\w)("+_alt(_FORMS)+r")(?!\w)",re.I)
_HEAD=re.compile(r"^(?:(?:please\s+)?(?:can|could|would|will) you\s+(?:please\s+)?|"
                 r"please\s+|i (?:want|need|would like) (?:you )?to\s+|"
                 r"i['’]d like (?:you )?to\s+|help me (?:to )?)",re.I)
_BLOCK=re.compile(r"\b(?:if|unless|not|never|don't|do not|cannot|whether|"
                  r"either|or|suppose|imagine|hypothetical|pretend|"
                  r"instead|rather than|how to|explain|why|maybe|perhaps)\b",re.I)
_STOP=set("a an the my your me our for to of in on by with from at this that please now immediately currently specific given particular specified available requested tool tools function functions operation action".split())


def _plain(s):
    s=re.sub(r"(?<=[a-z0-9])(?=[A-Z])|(?<=[A-Z])(?=[A-Z][a-z])"," ",s)
    return " ".join(re.findall(r"[\w-]+",s.replace("_"," ").casefold()))


def _object(s):
    if not s or len(s)>240 or re.search(r"[?!;:\n\"“”]",s) or _BLOCK.search(s):
        return ()
    # Do not reinterpret a second operation as a nominal argument.
    if re.search(r"\b(?:and|then|also)\s+(?:"+_alt(_OPERATIONS)+r")\b",s,re.I):
        return ()
    words=set(_plain(s).split())-_STOP
    return tuple(sorted(w[:-1] if len(w)>4 and w.endswith("s") and not w.endswith(("ss","us","is")) else w for w in words))


def _intent(question):
    if not isinstance(question,str) or len(question)>1200:
        return None
    raw=_HEAD.sub("",question.strip().rstrip("?.!")).strip()
    if _BLOCK.search(raw):
        return None
    m=re.fullmatch(r"("+_alt(_OPERATIONS)+r")\s+(.+)",raw,re.I)
    if not m:
        return None
    classes=_OPERATIONS[m[1].casefold()]
    # Read/computation can be answerable without a tool; a declaration
    # inventory alone cannot establish that the person's question is
    # unanswerable. Only external state/action requests qualify.
    if len(classes)!=1 or classes[0] in {"read","compute","create"}:
        return None
    # A request to provide or update information in this conversation
    # (e.g. "send me ...", "update me ...") does not itself authorize an
    # externally observable transition. Do not infer one from the verb.
    if classes[0] in {"send","modify"} and re.match(r"(?:me|us|this conversation|this chat)\b",m[2],re.I):
        return None
    obj=_object(m[2])
    return (classes[0],obj) if obj else None


def _inventory_actions(tool):
    text=_plain(tool.name+" "+tool.description)
    if _GENERIC.search(text):
        return None
    # Need an explicit operation in the declaration itself. A generic
    # name or a description with no operation does not close the inventory.
    classes=set()
    for m in _SCAN.finditer(text):
        classes.update(_FORMS[m[1].casefold()])
    return classes or None


def _denial(reply, intent):
    if not isinstance(reply,str) or len(reply)>400 or "?" in reply:
        return False
    raw=reply.strip().rstrip(".!")
    raw=re.sub(r"^(?:i(?: am|['’]m) sorry|sorry|unfortunately)[, ]+","",raw,flags=re.I)
    neg=(r"(?:i (?:cannot|can['’]t|am unable to|['’]m unable to|"
         r"do not have (?:the )?ability to|don['’]t have (?:the )?ability to|"
         r"do not have (?:a|any) tool (?:that can|to)|don['’]t have (?:a|any) tool (?:that can|to)|"
         r"do not have access to (?:a|any) tool (?:that can|to)|"
         r"don['’]t have access to (?:a|any) tool (?:that can|to))|"
         r"there (?:is|are) no (?:available )?tools? (?:that can|to))")
    # First bind the actual denied operation. A generic apology or a reply
    # denying a different action is not a certificate.
    m=re.fullmatch(neg+r"\s+("+_alt(_OPERATIONS)+r")\s+(.+)",raw,re.I)
    if not m:
        return False
    if _OPERATIONS[m[1].casefold()]!=(intent[0],):
        return False
    tail=re.sub(r"\s+(?:with (?:the )?(?:available|provided|declared) tools|"
                r"using (?:the )?(?:available|provided|declared) tools|"
                r"because (?:the )?(?:available|provided|declared) tools (?:do not|don't) support (?:that|this) (?:action|operation))$",
                "",m[2],flags=re.I)
    obj=_object(tail)
    # Identity is based on the complete requested object phrase, not the
    # presence of one shared topic word. A denial of a wider/different
    # object, an added claim, or a second action is unresolved.
    return bool(obj and obj==intent[1])


def operation_excluded(question,tool):
    """A known incompatible declaration cannot satisfy an explicit effect."""
    intent=_intent(question)
    if intent is None:
        return False
    acts=_inventory_actions(tool)
    return acts is not None and intent[0] not in acts


def unavailable_certificate(question, choices, tools):
    if not isinstance(tools,dict) or len(choices)<2 or len(set(choices))!=len(choices):
        return None
    intent=_intent(question)
    if intent is None:
        return None
    kind,_=intent
    evidence=[]
    for name,tool in sorted(tools.items()):
        acts=_inventory_actions(tool)
        if acts is None or kind in acts:
            return None
        evidence.append(tool.source+":declared-actions="+",".join(sorted(acts)))
    if not evidence:
        # Empty inventory is meaningful only for the explicit response task
        # of selecting among proposed tool calls and other responses.
        import json
        def proposed(text):
            try:
                x=json.loads(text)
                return isinstance(x,dict) and set(x)=={"name","arguments"} and isinstance(x["arguments"],dict)
            except (ValueError,TypeError,RecursionError):
                return False
        if not any(proposed(c) for c in choices):
            return None
        evidence=["closed-empty-tool-inventory"]
    selected=[i for i,c in enumerate(choices) if _denial(c,intent)]
    if len(selected)!=1:
        return None
    return selected[0],tuple(("action-contract-unavailable="+kind,*evidence))


def assess(question,choices,tools):
    """Same input, same independent observation; no answer cache."""
    ledger=request_ledger(question,choices,tools)
    gap=unavailable_certificate(question,choices,tools)
    if ledger and gap and ledger[0]!=gap[0]:
        return None
    if ledger or gap:
        return ledger or gap
    # A complete typed structured request is an extra capability only
    # when the existing request ledger and unavailable-operation proof did
    # not establish a proposition. The combined reader likewise preserves
    # all existing registered claims before reaching this native module.
    from .structured_request_frames import assess as structured_frames
    framed=structured_frames(question,choices,tools)
    if framed is not None:
        return framed
    from .nested_tool_frames import assess as nested_frames
    nested=nested_frames(question,choices,tools)
    if nested is not None:
        return nested
    from .explicit_json_request import assess as json_request
    return json_request(question,choices,tools)


def proof(question,choices,materials,kind="choice"):
    """Read the exact supplied materials and verify both candidate orders."""
    from .tool_support import observe_tools
    if kind!="choice" or len(choices)<2 or len(set(choices))!=len(choices):
        return None
    if any(not isinstance(k,str) or not isinstance(v,str) for k,v in materials):
        return None
    if len({k for k,_ in materials})!=len(materials):
        return None
    tools=observe_tools(question,materials)
    if tools is None:
        return None
    result=assess(question,choices,tools)
    if result is None:
        return None
    rev=assess(question,choices[::-1],tools)
    if rev is None or rev!=(len(choices)-1-result[0],result[1]):
        return None
    return result


class DeclaredToolEvidence:
    """Generic opt-in document observation module for the public API."""
    名前="declared-tool-evidence"
    版="1"

    def 資料観測(self,question,choices,records,kind,memory):
        from .module_contract import 命題観測
        materials=tuple((r.識別子,r.内容) for r in records)
        result=proof(question,tuple(choices),materials,kind)
        if result is None:
            return ()
        index,trace=result
        return (命題観測(choices[index],trace),)
