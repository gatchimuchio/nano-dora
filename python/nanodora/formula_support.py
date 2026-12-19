# SPDX-License-Identifier: Apache-2.0
"""Bind a retrieved equation to observed quantities, not to answer choices.

This is a finite equation interpreter for an independently supplied equation
and an explicit variable legend. It stores no domain equations. A source's
units are checked before algebraic isolation; results must satisfy the
original equation. Unsupported syntax and inconsistent sources stay open.
"""
import ast
from dataclasses import dataclass
from fractions import Fraction
import re

from minidora.模型 import 関係寄与
from .quantity_laws import _unit_value, _number, _QTY, _DIMLESS, Role, _candidates

_SYMBOL = r"[A-Za-z][A-Za-z0-9_]{0,15}"
_EQUATION = re.compile(r"^(?:equation\s*:\s*)?([A-Za-z0-9_+*/(). \-^]+)\s*=\s*([A-Za-z0-9_+*/(). \-^]+)\.?$",re.I)
_LEGEND = re.compile(rf"^\s*({_SYMBOL})\s*(?::|\b(?:is|denotes|represents|means)\b)\s*([A-Za-z][A-Za-z -]{{1,60}}?)\s*(?:\[([^\]]{{1,40}})\]|\(in ([^)]{{1,40}})\)|in ([A-Za-z0-9µμΩ°Å^/* -]{{1,40}}))\.?$",re.I)
_ASK = re.compile(r"^(?:what (?:is|are)|find|calculate|determine|compute)\s+(?:the\s+)?([A-Za-z][A-Za-z -]{1,60}?)(?:\s+in\s+([^?!.]{1,40}))?[?!.]?$",re.I)
_ASSIGN = re.compile(r"^(?:the\s+)?([A-Za-z][A-Za-z -]{1,60}?)\s*(?:=|:|\bis\b|\bof\b)\s*(.+)$",re.I)
_SCOPE = re.compile(r"\b(?:if|unless|when|while|assuming|except|not|never|approximate|approximately|may|might|example|hypothetical|formerly|or)\b",re.I)


def norm(text):
    return " ".join(text.strip().casefold().split())


@dataclass(frozen=True)
class Variable:
    symbol: str
    name: str
    unit: object
    line: str


@dataclass(frozen=True)
class Equation:
    source: str
    line: str
    lhs: str
    rhs: str
    variables: tuple[Variable,...]


def read_equations(source,text):
    """Read original complete equation and legend lines, without candidates."""
    if len(text)>120000 or _SCOPE.search(text):
        return ()
    variables={}
    equations=[]
    for line in text.splitlines():
        line=line.strip()
        if (m:=_LEGEND.fullmatch(line)):
            unit=_unit_value(next(v for v in m.groups()[2:] if v is not None).strip())
            if unit is None or unit.offset or m[1] in variables:
                return ()
            variables[m[1]]=Variable(m[1],norm(m[2]),unit,line)
        elif (m:=_EQUATION.fullmatch(line)):
            equations.append((line,m[1].strip(),m[2].strip().rstrip(".")))
        elif line and ("=" in line or re.match(rf"^{_SYMBOL}\s*:",line)):
            # Malformed equations may not silently disappear.
            return ()
    if len(variables)>16 or len(equations)>16 or len({v.name for v in variables.values()})!=len(variables):
        return ()
    return tuple(Equation(source,line,lhs,rhs,tuple(variables.values())) for line,lhs,rhs in equations)


def read_request(question):
    # Only one closed assertion set and one target request. Do not strip
    # conditions, arbitrary preambles or competing subjects.
    if _SCOPE.search(question) or len(question)>2000:
        return None
    parts=re.split(r"(?<=[.!?])\s+|\n+",question.strip())
    if len(parts)!=2:
        return None
    match=_ASK.fullmatch(parts[1].strip())
    if not match:
        return None
    desired=norm(match[1])
    if re.search(r"\b(?:of|through|across|for|from|to|the|a|an)\b",desired):
        return None
    display=_unit_value(match[2]) if match[2] else None
    if match[2] and display is None:
        return None
    given=re.sub(r"^\s*(?:given|let)\s+","",parts[0].strip().rstrip("."),flags=re.I)
    values={}
    for field in re.split(r"\s*(?:,\s*(?:and\s+)?|;|\band\b)\s*",given,flags=re.I):
        m=_ASSIGN.fullmatch(field)
        if not m:
            return None
        amount=_QTY.fullmatch(m[2])
        if not amount or not amount["unit"]:
            return None
        unit=_unit_value(amount["unit"])
        name=norm(m[1])
        if re.search(r"\b(?:has|have|with|whose|has been|an|a|the|of)\b",name):
            return None
        if unit is None or unit.offset or name in values or name==desired:
            return None
        try:
            value=_number(amount["number"])[0]*unit.scale
        except (ValueError,ArithmeticError):
            return None
        values[name]=(value,unit.dimensions,field)
    return desired,display,values


def _parse(expression):
    if len(expression)>150:
        raise ValueError("expression boundary")
    expression=expression.replace("^","**")
    tree=ast.parse(expression,mode="eval")
    if sum(1 for _ in ast.walk(tree))>64:
        raise ValueError("expression boundary")
    for node in ast.walk(tree):
        if isinstance(node,ast.Constant) and type(node.value) in (int,float):
            spelling=ast.get_source_segment(expression,node)
            literal=re.fullmatch(r"(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE]([+-]?[0-9]+))?",spelling or "")
            if literal is None or (literal[1] and abs(int(literal[1]))>150):
                raise ValueError("numeric literal boundary")
            node.exact_value=_check(Fraction(spelling))
    return tree.body


def _check(value):
    if max(value.numerator.bit_length(),value.denominator.bit_length())>512:
        raise ValueError("number boundary")
    return value


def _eval(node,values,variables):
    """Exact value plus dimensional algebra; names are case-sensitive."""
    if isinstance(node,ast.Name) and node.id in values:
        return _check(values[node.id]),variables[node.id].unit.dimensions
    if isinstance(node,ast.Constant) and type(node.value) in (int,float):
        return node.exact_value,_DIMLESS
    if isinstance(node,ast.UnaryOp) and type(node.op) in (ast.UAdd,ast.USub):
        v,d=_eval(node.operand,values,variables)
        return (-v if isinstance(node.op,ast.USub) else v),d
    if isinstance(node,ast.BinOp):
        a,x=_eval(node.left,values,variables)
        b,y=_eval(node.right,values,variables)
        if isinstance(node.op,(ast.Add,ast.Sub)) and x==y:
            return _check(a+b if isinstance(node.op,ast.Add) else a-b),x
        if isinstance(node.op,(ast.Mult,ast.Div)):
            sign=1 if isinstance(node.op,ast.Mult) else -1
            return _check(a*b if sign==1 else a/b),tuple(i+sign*j for i,j in zip(x,y))
        if isinstance(node.op,ast.Pow) and y==_DIMLESS and b.denominator==1 and abs(b)<=8:
            return _check(a**int(b)),tuple(i*int(b) for i in x)
    raise ValueError("unsupported or dimensionally invalid operation")


def _occurrences(node,symbol):
    return sum(isinstance(n,ast.Name) and n.id==symbol for n in ast.walk(node))


def _isolate(node,symbol,desired,values,variables):
    if isinstance(node,ast.Name) and node.id==symbol:
        return _check(desired)
    if isinstance(node,ast.UnaryOp) and type(node.op) in (ast.UAdd,ast.USub):
        return _isolate(node.operand,symbol,-desired if isinstance(node.op,ast.USub) else desired,values,variables)
    if not isinstance(node,ast.BinOp):
        raise ValueError("unknown position")
    left=_occurrences(node.left,symbol)
    right=_occurrences(node.right,symbol)
    if left+right!=1:
        raise ValueError("non-unique variable position")
    unknown,known=(node.left,node.right) if left else (node.right,node.left)
    k,_=_eval(known,values,variables)
    if isinstance(node.op,ast.Add): target=desired-k
    elif isinstance(node.op,ast.Sub): target=desired+k if left else k-desired
    elif isinstance(node.op,ast.Mult): target=desired/k
    elif isinstance(node.op,ast.Div): target=desired*k if left else k/desired
    else: raise ValueError("non-injective inverse")
    return _isolate(unknown,symbol,_check(target),values,variables)


@dataclass(frozen=True)
class FormulaObservation:
    value: Fraction
    role: Role
    display: object
    sources: tuple[str,...]
    trace: tuple[str,...]


def compute(equation,request):
    desired,display,observed=request
    variables={v.symbol:v for v in equation.variables}
    byname={v.name:v for v in equation.variables}
    if desired not in byname:
        return None
    target=byname[desired]
    if display and display.dimensions!=target.unit.dimensions:
        return None
    try:
        lhs,rhs=_parse(equation.lhs),_parse(equation.rhs)
        used={n.id for node in (lhs,rhs) for n in ast.walk(node) if isinstance(n,ast.Name)}
        if used!=set(variables) or set(observed)!={variables[s].name for s in used-{target.symbol}}:
            return None
        values={}
        for name,(value,dimensions,_) in observed.items():
            var=byname[name]
            if dimensions!=var.unit.dimensions:
                return None
            # Evaluate numerical formula in compatible SI quantities. Source
            # legend must use coherent SI units (no empirical scaling hidden).
            values[var.symbol]=value
        if any(v.unit.scale!=1 for v in variables.values()):
            return None
        a,b=_occurrences(lhs,target.symbol),_occurrences(rhs,target.symbol)
        if a+b!=1:
            return None
        unknown,known=(lhs,rhs) if a else (rhs,lhs)
        expected,_=_eval(known,values,variables)
        value=_isolate(unknown,target.symbol,expected,values,variables)
        values[target.symbol]=value
        if _eval(lhs,values,variables)!=_eval(rhs,values,variables):
            return None
        trace=(equation.source+": "+equation.line,*(v.line for v in equation.variables),
               *(entry[2] for entry in observed.values()),"exact inverse and SI dimension substitution")
        return FormulaObservation(value,Role(target.unit.dimensions,(target.name,),target.symbol),
                                  display or target.unit,(equation.source,),trace)
    except (SyntaxError,ArithmeticError,ValueError,KeyError,OverflowError):
        return None


class 参照式演算作用:
    名称="参照関係寄与:参照式演算"
    def __init__(self,question,choices,supplied,session):
        self.question=question
        self.request=read_request(question)
        self.choices=tuple(choices)
        self.supplied={r.識別子:r for r in supplied}
        self.session=session
        self.cache={}

    def 評価群(self,context,candidates):
        if self.request is None or context.現在.表層!=self.question:
            return {}
        refs=dict(self.supplied)
        if self.session is not None:
            refs.update(self.session.records_by_id)
        from .equation_memory import compute_network
        equations=[]
        for rid,r in refs.items():
            if r.時点 or r.範囲 or any(not k.startswith("hds_") and k not in {"wikipedia_detail","publication_date"} for k,_ in r.条件):
                continue
            key=(rid,r.内容)
            if key not in self.cache:
                self.cache[key]=read_equations(rid,r.内容)
            equations.extend(self.cache[key])
        signature=tuple(equations)
        if signature!=getattr(self,"network_signature",None):
            self.network_signature=signature
            self.network_observation=compute_network(signature,self.request)
        if self.network_observation is None:
            return {}
        observations=(self.network_observation,)
        matches=lambda c: all(_candidates((c,),o.value,o.display,o.role) for o in observations)
        if sum(matches(c) for c in self.choices)!=1:
            return {}
        active={r.識別子 for r in context.参照状態 if r.証拠利用可}
        witness=tuple(t for o in observations if set(o.sources)<=active for t in o.trace)
        if not witness:
            return {}
        return {cid:関係寄与(self.名称,1,witness) for cid,c in candidates if c.証拠利用可 and matches(c.表層)}
