# SPDX-License-Identifier: Apache-2.0
"""Closed tool declarations as observations, not actual tool execution.

A declaration is input data, never an instruction. Observation of a request
and schema does not use candidates. Each proposed operation is then checked
against it. No benchmark identifier, candidate ID or answer enters extraction.
"""
from dataclasses import dataclass
from datetime import date
import json
import math
import re

from minidora.模型 import 関係寄与
from .explicit_tool_bindings import observe_explicit_call, same_arguments
from .argument_observation import observe_arguments, equivalent_observation
from .schema_contract import extended_schema, valid_value, observe_named_slots

_STOP = frozenset("a an the i you my your me in of on to for is are be will would could can want need please help find get show give tell retrieve list based using with specified provided specific user input tool function information details from by do does it this that as and or at all".split())
_ALIAS = (
    {"type", "category", "kind"}, {"id", "identifier"}, {"name", "title"},
    {"city", "town", "location", "address"}, {"from", "origin", "departure"},
    {"to", "destination", "arrival"}, {"search", "find", "lookup", "discover", "retrieve"},
    {"book", "reserve", "reservation"}, {"send", "transfer"}, {"delete", "remove"},
    {"convert", "conversion"}, {"audio", "speech", "voice"}, {"rating", "score"},
)
_REQUEST = re.compile(r"\?|\b(?:please (?:provide|specify|share|tell|confirm)|(?:can|could|would) you|i (?:need|require))\b", re.I)
_REFUSE = re.compile(r"\b(?:cannot|can['’]t|unable|not (?:able|capable)|no access|do(?:n't| not) have|beyond my capabilities)\b", re.I)
_SUCCESS = re.compile(r"\b(?:i (?:have |already )?(?:found|booked|sent|ordered|completed)|here (?:are|is)|has been (?:confirmed|booked|sent))\b", re.I)
_NEGATED = re.compile(r"\b(?:do not|don't|never|instead of|rather than|not|except)\b", re.I)
_NUM = re.compile(r"(?<![\w.+-])-?\d+(?:\.\d+)?(?!\w|[.,]\d)")


# Distinguish requested state transitions and read operations. These are
# grammatical action classes, not tool names or stored service facts.
_ACTIONS = {
    "read": {"find","search","lookup","discover","retrieve","fetch","check","list","show","browse","locate","get","review"},
    "book": {"book","reserve","purchase","buy","rent","order"},
    "send": {"send","transfer","pay","payment","submit"},
    "play": {"play","listen","stream","speak"},
    "write": {"create","add","update","modify","edit","set","change"},
    "remove": {"remove","delete","cancel","erase"},
    "switch": {"switch","turn","enable","disable","activate","deactivate"},
    "calculate": {"calculate","compute","sort","multiply","divide","subtract","sum"},
}
_EXTERNAL_DOMAINS = (
    {"weather","forecast","temperature"}, {"movie","film","cinema","theater","theatre"},
    {"music","song","track","album","playlist","audio","speech","voice"},
    {"hotel","house","apartment","accommodation","lodging"},
    {"bus","train","flight","plane","airline","airport","ticket"},
    {"event","concert","performance","festival"},
    {"payment","money","bank","account","transaction","fund","balance"},
    {"service","provider","repair","cleaning","ironing"},
    {"restaurant","food","meal","cuisine","delivery"},
    {"device","volume","alarm","timer","wifi","computer"},
    {"profile","project","record","file","document","website","database"},
    {"news","stock","price","market","parcel","shipment","tracking"},
)
_GENERAL_DENIAL = re.compile(r"\b(?:no access|cannot access|unable to access|not equipped|not able|not capable|real[- ]time|internet|database|external|tool|function|capabilit(?:y|ies))\b",re.I)
_MIXED = re.compile(r"\b(?:i (?:can|could) (?:tell|confirm|recommend|show|play|provide)|i (?:already |have )?(?:found|booked|sent|retrieved|ordered)|here (?:are|is)|your (?:result|total) is|(?:however|but)[, ]+(?:it is|there (?:is|are)|the \w+ is))\b",re.I)


def _actions(text):
    words=_words(text)
    return {kind for kind,terms in _ACTIONS.items() if words & terms}


def _domains(text):
    words=_words(text)
    return {i for i,terms in enumerate(_EXTERNAL_DOMAINS) if words & terms}


def _operational_gap(question, tools):
    """An explicit closed inventory permits a scoped capability observation.

    A generic or semantically unresolved declaration prevents a negative
    conclusion. Mere lack of word intersection is never sufficient.
    """
    if re.search(r"['\"]|\n[-*]|\b(?:classify|execute|run|command|script|code|app|system)\b",question,re.I):
        return ()
    actions,domains = _actions(question),_domains(question)
    if not actions or not domains or _NEGATED.search(question):
        return ()
    if not tools:
        return ("closed-empty-tool-inventory","requested-action="+",".join(sorted(actions)))
    # A request may contain a subsidiary read action (e.g. find and buy);
    # a declaration fulfilling it is not proof that the transaction is possible.
    primary=actions-{"read"} if len(actions)>1 else actions
    if len(primary)!=1 or (len(actions)>1 and primary=={"write"}):
        return ()
    action=next(iter(primary))
    contrasts=[]
    for tool in tools.values():
        description=tool.name+" "+tool.description
        if re.search(r"\b(?:execute|command|script|arbitrary|general purpose|os\.system)\b",description,re.I):
            return ()
        available_actions=_actions(description)
        available_domains=_domains(description)
        if not available_actions or not available_domains:
            return ()
        if action in available_actions and domains & available_domains:
            return ()
        if action in available_actions and not (domains & available_domains):
            contrasts.append(tool.source+":different-object-domain")
        elif domains & available_domains:
            contrasts.append(tool.source+":different-operation")
        else:
            contrasts.append(tool.source+":different-operation-and-domain")
    return tuple(contrasts)+("requested-action="+action,)


def _denial_relation(reply,question,tools):
    if not _REFUSE.search(reply) or _REQUEST.search(reply) or _SUCCESS.search(reply) or _MIXED.search(reply):
        return ()
    if _NUM.search(reply) and any(v not in _NUM.findall(question) for v in _NUM.findall(reply)):
        return ()
    # A denial of a different operation is not a denial of this request.
    request_actions,reply_actions=_actions(question),_actions(reply)
    if reply_actions and request_actions and not (reply_actions & request_actions):
        return ()
    if not (_domains(reply) & _domains(question) or
            (_actions(reply) & _actions(question)) or _GENERAL_DENIAL.search(reply)):
        return ()
    return _operational_gap(question,tools)


def _load(text):
    def pairs(items):
        result = {}
        for k, v in items:
            if k in result:
                raise ValueError("duplicate key")
            result[k] = v
        return result
    try:
        if len(text) > 100000:
            return None
        value = json.loads(text, object_pairs_hook=pairs,
                           parse_constant=lambda s: (_ for _ in ()).throw(ValueError(s)))
        return value if isinstance(value, dict) else None
    except (ValueError, RecursionError, TypeError):
        return None


def _words(text):
    text = re.sub(r"(?<=[a-z])(?=[A-Z])", " ", text)
    words = set(re.findall(r"[^\W_]+", text.casefold()))
    words |= {w[:-1] for w in words if len(w) > 4 and w.endswith("s")}
    return words


def _roles(text):
    words = _words(text)
    for group in _ALIAS:
        if words & group:
            words |= group
    return words


def _type_ok(value, schema, depth=0):
    if extended_schema(schema):
        return valid_value(value,schema)
    if depth > 8 or not isinstance(schema, dict):
        return False
    if "enum" in schema and (not isinstance(schema["enum"], list) or not any(
            type(x) is type(value) and x == value for x in schema["enum"])):
        return False
    kind = schema.get("type")
    if kind == "string":
        return type(value) is str and bool(value.strip())
    if kind == "integer":
        return type(value) is int
    if kind in ("number", "float"):
        return type(value) is int or type(value) is float and math.isfinite(value)
    if kind == "boolean":
        return type(value) is bool
    if kind == "array":
        return isinstance(value, list) and all(_type_ok(v, schema.get("items"), depth+1) for v in value)
    if kind in ("object", "dict"):
        if not isinstance(value, dict):
            return False
        props = schema.get("properties", {})
        required = schema.get("required", [])
        return (isinstance(props, dict) and isinstance(required, list)
                and all(k in value for k in required)
                and all(k in props and _type_ok(v, props[k], depth+1) for k,v in value.items()))
    return False


def _literal(question, value):
    if type(value) is bool or value is None:
        return False
    raw = str(value)
    if type(value) is float and value.is_integer():
        raw = str(int(value))
    if re.fullmatch(r"-?\d+(?:\.\d+)?", raw):
        return raw in _NUM.findall(question)
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", raw):
        try:
            d = date.fromisoformat(raw)
            month = "January February March April May June July August September October November December".split()[d.month-1]
            named = rf"(?:{month}|{month[:3]}\.?)"
            day = rf"0?{d.day}(?:st|nd|rd|th)?"
            return bool(re.search(rf"\b(?:{d.year}[-./]0?{d.month}[-./]0?{d.day}|(?:{named} {day}|{day} (?:of )?{named}),? {d.year})\b",question,re.I))
        except ValueError:
            return False
    return bool(raw.strip() and re.search(r"(?<!\w)"+re.escape(raw)+r"(?!\w)", question, re.I))


def _described_literal(question, value, description):
    # A finite value→meaning mapping is supplied by the declaration itself.
    # No external IDs or knowledge are kept in the module.
    raw = re.escape(str(value))
    for match in re.finditer(rf"(?<![\w.]){raw}\s+(?:corresponds? to|represents?|means?|for|=|:)\s+([^,.;]+)", description, re.I):
        phrase = re.sub(r"^(?:the|a|an)\s+", "", match[1].strip(), flags=re.I)
        if _literal(question, phrase) or _literal(question, phrase+"s"):
            return True
    return False


def _grounded(question, value, spec, field):
    if isinstance(value, list):
        if not value:
            return False
        for m in re.finditer(r"\[[^\[\]\n]{1,4096}\]",question):
            try:
                if json.loads(m[0])==value:
                    return True
            except ValueError:
                pass
        return all(_grounded(question, v, spec.get("items",{}), field) for v in value)
    if isinstance(value, dict):
        return all(_grounded(question, v, spec.get("properties",{}).get(k,{}),k) for k,v in value.items())
    if _described_literal(question,value,str(spec.get("description",""))):
        return True
    if type(value) is int and _words(field) & {"year","month","day"}:
        months="January February March April May June July August September October November December".split()
        month_pattern="|".join(months)
        matches=list(re.finditer(rf"\b(?:({month_pattern})\s+(\d{{1,2}})(?:st|nd|rd|th)?[,]?\s+(\d{{4}})|(\d{{1,2}})(?:st|nd|rd|th)?\s+(?:of\s+)?({month_pattern})\s+(\d{{4}}))\b",question,re.I))
        if len(matches)==1:
            m=matches[0]
            month,day,year=(m[1],m[2],m[3]) if m[1] else (m[5],m[4],m[6])
            try:
                d=date(int(year),next(i+1 for i,v in enumerate(months) if v.casefold()==month.casefold()),int(day))
                roles=_words(field)&{"year","month","day"}
                if len(roles)==1:
                    return getattr(d,next(iter(roles)))==value
            except (ValueError,StopIteration):
                return False
    if not _literal(question, value):
        return False
    # Directional fields need assigned roles; equal literal matches alone are
    # insufficient to establish origin and destination.
    role = _words(field)
    start = role & {"origin","departure","from","start"}
    end = (role & {"destination","arrival","to","end"}) and not start
    if start or end:
        marker = r"(?:from|depart(?:ing)? from|origin(?: is)?|start(?:ing)? (?:at|from))" if start else r"(?:to|towards|arriv(?:e|ing) (?:at|in)|destination(?: is)?|end(?:ing)? at)"
        return bool(re.search(marker+r"\s+"+re.escape(str(value))+r"(?!\w)",question,re.I))
    if type(value) in (int,float):
        # A literal requires a local role witness. The permitted terms are
        # derived from the supplied field and its declaration, not a lookup table.
        roles = _roles(field) - _STOP
        raw = str(value)
        if type(value) is float and value.is_integer():
            raw = str(int(value))
        for m in re.finditer(r"(?<![\w.+-])"+re.escape(raw)+r"(?!\w|[.,]\d)",question):
            around = question[max(0,m.start()-40):m.start()].split(",")[-1] + " " + question[m.end():m.end()+24].split(",")[0]
            if roles & _words(around):
                return True
        return False
    return True


@dataclass(frozen=True)
class ToolObservation:
    name: str
    description: str
    source: str
    schema: dict
    topic: frozenset


def observe_tools(question, references):
    """Read the closed inventory; return None if not exclusively declarations."""
    if not references:
        return {}
    tools = {}
    for identifier, text in references:
        obj = _load(text)
        if not obj or not isinstance(obj.get("name"),str) or not isinstance(obj.get("description"),str):
            return None
        schema = obj.get("parameters")
        if not isinstance(schema,dict) or schema.get("type") not in ("dict","object"):
            return None
        props, req = schema.get("properties"), schema.get("required",[])
        if not isinstance(props,dict) or not isinstance(req,list) or not all(isinstance(k,str) and k in props for k in req):
            return None
        if any(not isinstance(p,dict) or not ({"type","enum","const","oneOf","anyOf","allOf"} & p.keys())
               for p in props.values()) or obj["name"] in tools:
            return None
        topic = (_words(obj["name"]+" "+obj["description"]) - _STOP) & (_words(question) - _STOP)
        tools[obj["name"]] = ToolObservation(obj["name"], obj["description"], identifier, schema, frozenset(topic))
    return tools


def inspect_call(question, tool, arguments, *, _observed=None, _slots=None):
    """Relations between a proposed call and observed request/schema."""
    # Fully explicit named requests establish parameter roles independently
    # of the proposed call. Text inside JSON values remains data; it is not
    # a negation/disjunction of the outer request. Malformed explicit syntax
    # may not fall through into ordinary lexical binding.
    explicit = observe_explicit_call(question)
    if explicit is not None:
        if (explicit.arguments is None or explicit.name != tool.name or
                not isinstance(arguments,dict) or not _type_ok(arguments,tool.schema) or
                not same_arguments(explicit.arguments,arguments)):
            return None
        return (tool.source,"declared="+tool.name,"explicit-request="+tool.name,
                "bound="+",".join(sorted(arguments)))
    if not tool.topic or not isinstance(arguments,dict):
        return None
    # A schema-valid call with a matching topic still cannot implement a
    # different explicitly requested external action. Unknown/ambiguous
    # declaration semantics do not license this exclusion.
    from .tool_evidence import operation_excluded
    if operation_excluded(question,tool):
        return None
    if not _type_ok(arguments, tool.schema):
        return None
    props = tool.schema["properties"]
    # The natural-language route may bind only declared names. Explicit
    # JSON requests above may additionally use an explicitly typed map.
    if any(k not in props for k in arguments):
        return None
    named = _slots if _slots is not None else (
        observe_named_slots(question,props) if ":" in question or "=" in question else None)
    if named is not None and named.conflicts:
        return None
    structured = named.values if named is not None else {}
    outer = named.outer if structured else question
    if _NEGATED.search(outer) or structured and re.search(
            r"\b(?:if|unless|suppose|imagine|example|hypothetical|pretend|instead|maybe|perhaps)\b",outer,re.I):
        return None
    if structured:
        requested=_actions(outer)
        declared=_actions(tool.name+" "+tool.description)
        direct_name=bool(re.search(r"\b(?:call|use|invoke|run|execute)\s+(?:the\s+)?(?:tool\s+)?"+
                                   re.escape(tool.name)+r"(?![\w.-])",outer,re.I))
        if not direct_name and not requested&declared:
            return None
    # Structured assignments have exact name/value identity. No ordinary
    # text or casefolding may alter JSON data or move it to another field.
    for key,value in structured.items():
        if key not in arguments:
            if ("default" not in props[key] or not _type_ok(props[key]["default"],props[key])
                    or not same_arguments(value,props[key]["default"])):
                return None
        elif not same_arguments(value,arguments[key]):
            return None
    # Unassigned roles are derived from the outer request, never from
    # strings/objects inside an explicitly observed argument.
    observed = (observe_arguments(outer,props) if structured or _observed is None else _observed)
    if observed.conflicts:
        return None
    for key,value in observed.values.items():
        if key in structured:
            if not equivalent_observation(value,structured[key],props[key]):
                return None
            continue
        # An explicitly requested optional value cannot silently disappear,
        # unless its declared default has exactly the same meaning.
        if key not in arguments:
            if ("default" not in props[key] or not _type_ok(props[key]["default"],props[key])
                    or not equivalent_observation(value,props[key]["default"],props[key])):
                return None
        elif not equivalent_observation(value,arguments[key],props[key]):
            return None
    if any(k not in observed.values and k not in structured and not _grounded(outer,v,props[k],k)
           for k,v in arguments.items()):
        return None
    # Repeated numeric literals must correspond to distinct role-bearing
    # observations, not one quantity reused for several parameters.
    vals = [str(v) for v in arguments.values() if type(v) in (int,float)]
    for v in set(vals):
        if vals.count(v) > 1 and _NUM.findall(question).count(v) < vals.count(v):
            return None
    # Disjunction and negative scope require explicit resolution.
    if re.search(r"\bor\b", outer, re.I) and not re.search(r"\bor (?:more|less|higher|lower)\b",outer,re.I):
        return None
    # Keep the original evidence vector when the earlier local witnesses
    # are already sufficient; a lossless response-task wrapper must not
    # look like a different proposition solely because we verified a role
    # more strongly. Mark roles that actually needed the new observation.
    derived=tuple(sorted(k for k,v in arguments.items() if (k in observed.values or k in structured)
                         and not _grounded(question,v,props[k],k)))
    return tuple([tool.source,"declared="+tool.name,"topic="+",".join(sorted(tool.topic)),
                  "bound="+",".join(sorted(arguments)),*(
                      ["typed-role-observed="+",".join(derived)] if derived else [])])

def _missing_slots(question, tool):
    """Only slot domains with a detectable closed identity or finite value set."""
    missing = []
    for field in tool.schema.get("required", []):
        spec = tool.schema["properties"][field]
        roles = _words(field)
        description = str(spec.get("description",""))
        if "enum" in spec and isinstance(spec["enum"],list) and spec["enum"]:
            if re.search(r"\b(?:timezone|time zone)\b",field,re.I) and re.search(r"\b[A-Z]{2,5}\b",question):
                continue
            if "default" in spec or any(isinstance(v,str) and re.sub(r"[^a-z]","",v.casefold()) in {"dontcare","any","none","nopreference"} for v in spec["enum"]):
                continue
            if any(_literal(question,v) or _described_literal(question,v,description) for v in spec["enum"]):
                continue
            # A partial lexical value can be a paraphrase. Do not declare missing.
            if any(_roles(str(v)) & _roles(question) or _actions(str(v)) & _actions(question) for v in spec["enum"]):
                continue
            missing.append(field)
        elif roles & {"id","identifier"}:
            if _NUM.search(question) or re.search(r"\b(?:id|identifier|code)\b",question,re.I):
                continue
            # A supplied mapping may already identify the requested entity.
            if re.search(r"\b(?:example|represents?|corresponds?|means?)\b",description,re.I):
                continue
            missing.append(field)
    return tuple(missing)


def _requests_missing(reply, question, tools):
    if not _REQUEST.search(reply) or _REFUSE.search(reply) or _SUCCESS.search(reply):
        return ()
    requested_actions = _actions(question)
    applicable = [t for t in tools.values() if t.topic and (
        not requested_actions or requested_actions & _actions(t.name+" "+t.description))]
    # Competing relevant tools can have different requirements.
    if len(applicable) != 1:
        return ()
    tool = applicable[0]
    fields = _missing_slots(question, tool)
    if not fields:
        return ()
    tokens = _roles(reply)
    if any((_roles(k) - _STOP).issubset(tokens) for k in fields):
        return (tool.source, "required-unobserved="+",".join(fields))
    return ()



class ツール関係作用:
    """Consume declared data inside the normal HDS evaluation pass."""
    名称 = "参照関係寄与:宣言ツール適合"

    def __init__(self, question, tools, original_candidates):
        self.question = question
        self.tools = tools
        self.original_candidates = tuple(original_candidates)
        self._argument_bindings = {}
        self._named_bindings = {}

    def _relation(self, text):
        obj = _load(text)
        if obj is None:
            trace = _requests_missing(text,self.question,self.tools)
            if not trace:
                trace = _denial_relation(text,self.question,self.tools)
            return (1,trace) if trace else (0,())
        if set(obj)!={"name","arguments"} or not isinstance(obj["name"],str):
            return (0,())
        tool = self.tools.get(obj["name"])
        if tool is None:
            # Absence of this proposed operation is a refutation of this
            # call, not by itself proof of an alternative refusal.
            return (-1,("undeclared="+obj["name"],))
        if tool.name not in self._argument_bindings:
            self._argument_bindings[tool.name]=observe_arguments(self.question,tool.schema["properties"])
        if tool.name not in self._named_bindings:
            self._named_bindings[tool.name]=observe_named_slots(self.question,tool.schema["properties"])
        trace = inspect_call(self.question,tool,obj["arguments"],_observed=self._argument_bindings[tool.name],
                             _slots=self._named_bindings[tool.name])
        return (1,trace) if trace else (0,())

    def 評価群(self, context, candidates):
        if context.現在.表層 != self.question:
            return {}
        # A local projection must not erase an alternative declared tool or
        # a competing supported proposition. Evaluate the original inventory
        # and original hypotheses even in a narrowed core view.
        present = {r.識別子 for r in context.参照状態 if r.証拠利用可}
        if not {t.source for t in self.tools.values()} <= present:
            return {}
        if len(set(self.original_candidates))!=len(self.original_candidates):
            return {}
        relations={c:self._relation(c) for c in self.original_candidates}
        count=sum(sign>0 for sign,_ in relations.values())
        # A coarse missing-field or unavailable-operation hypothesis is not
        # a completed role ledger. Registered document integration already
        # refuses to count such a hypothesis as positive evidence; it must
        # not prevent an independent, fully bound request proof from being
        # attempted. Existing exact call witnesses keep precedence.
        strong=any(sign>0 and not any(f.startswith(("required-unobserved=","requested-action="))
                    for f in trace) for sign,trace in relations.values())
        if not strong:
            from .schema_request_ledger import assess
            outcome=assess(self.question,self.original_candidates,self.tools)
            if outcome is not None:
                index,trace=outcome
                target=self.original_candidates[index]
                if relations[target][0]>=0:
                    return {cid:関係寄与(self.名称,1,trace) for cid,c in candidates
                            if c.証拠利用可 and c.表層==target}
        if count!=1:
            return {}
        result = {}
        for cid, c in candidates:
            if not c.証拠利用可:
                continue
            sign, trace = relations[c.表層] if c.表層 in relations else self._relation(c.表層)
            if sign:
                result[cid] = 関係寄与(self.名称,sign,trace)
        return result
