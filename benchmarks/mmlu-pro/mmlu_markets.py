# SPDX-License-Identifier: Apache-2.0
"""Commercial and market models for self-contained English exercises.

Quantities are rational until the final display operation. Comparative statics
use signs of isolated shocks. Neither choice coordinates nor identifiers enter
the models. Ambiguous signs and missing model assumptions can prevent a match.
"""
from __future__ import annotations

from fractions import Fraction as F
from math import prod
import re

from mmlu_commerce import _MIX, _MONEY, _N, _RATE, _WORDS, _num
from mmlu_interest import _pick

Result = tuple[int, str, str, str]
_AMOUNT = rf"\$ *({_N})"
_RATE_TEXT = rf"({_N}) *(?:%|percent)"
_SCALE = {"":1, "thousand":10**3, "million":10**6, "billion":10**9}
_COUNT = "(?:" + "|".join(_WORDS[1:]) + r"|\d{1,3})"


def _unique(c, key, trace, expected, parse):
    hits = [i for i, text in enumerate(c) if parse(text) == expected]
    if len(hits) == 1:
        return hits[0], "markets_"+key, trace, str(expected)
    return None


def _scalar(c, key, trace, value, unit=""):
    if unit:
        if not all(x.endswith(" "+unit) for x in c):
            return None
        c = tuple(x.removesuffix(" "+unit) for x in c)
    p = _pick(c, key, trace, F(value), all(x.endswith("%") for x in c))
    if p:
        return p[0], "markets_"+key, p[2], p[3]+(" "+unit if unit else "")
    return None


def _cash(s):
    if m := re.fullmatch(rf"(-?){_AMOUNT}(?: (thousand|million|billion))?",s):
        return (-1 if m[1] else 1)*_num(m[2])*_SCALE[m[3] or ""]
    return None


def _scaled(q):
    return tuple(_num(x)*_SCALE[scale] for x,scale in
                 re.findall(rf"{_AMOUNT}(?: (thousand|million|billion))?",q))


def _round(x, places=0):
    d = 10**places
    return (1 if x>=0 else -1)*F(int(abs(x)*d + F(1,2)),d)


def _two(c, rule, trace, values, pattern):
    def parse(text):
        if m := re.fullmatch(pattern,text):
            return tuple(_num(s) for s in m.groups())
        return None
    return _unique(c,rule,trace,values,parse)


def _money_effect(text):
    """Read signed changes in monetary aggregates, retaining scale."""
    if text in ("no change", "no change in the money supply"):
        return F(0)
    text = re.sub(r"^(?:real gdp|the money supply) (?:will |has )?", "", text)
    text = re.sub(r"^(?:an? )?", "", text)
    text = re.sub(r"(?: in nnp| to the money supply| from the money supply)$", "", text)
    m = re.fullmatch(
        r"(increase|decrease|reduction|add|subtract)(?:d|s)?(?: of the money supply)?"
        r"(?: it)?(?: of| by)? (\$.*)", text)
    if m and (v := _cash(m[2])) is not None:
        return v if m[1] in ("increase","add") else -v
    return None


def _bank(q,c,m,r):
    if ("required to reserve" in q and len(m)==2 and "checking deposits" in q
            and "reserve ratio" in q and "excess reserves" in q and not r):
        deposits, required = m
        if required > deposits or q.index("checking deposits") > q.index("required to reserve"):
            return None
        ratio = required/deposits
        free = deposits-required
        trace = f"fresh cash deposit only: r={required}/{deposits}, initially free={free}"
        if "multiplier" in q:
            def table(text):
                match = re.fullmatch(rf"{_RATE_TEXT} {_AMOUNT} m *= *({_N})", text)
                if match:
                    return tuple(_num(x) for x in match.groups())
                return None
            return _unique(c,"reserves",trace+f", full redeposit multiplier=1/({ratio})",
                           (100*ratio,free,1/ratio),table)
        return _two(c,"required",trace,(100*ratio,free),rf"{_RATE_TEXT} {_AMOUNT} in excess reserves")
    if "immediate effect" in q and "money supply" in q and len(m)==2 and not r:
        if re.search(r"deposit of \$.* in currency.*grants a loan of \$",q):
            return _unique(c,"immediate_loan",f"currency -{m[0]}; deposits +{m[0]}+{m[1]}",
                           m[1],_money_effect)
    if len(r)!=1 or not 0<r[0]<=1:
        return None
    ratio = r[0]
    if ("open market" in q and "money supply" in q and len(m)==1
            and "reserve requirement" in q and "excess" not in q and "currency" not in q):
        trade = re.search(r"\b(?:fed|central bank) (buys|sells) \$",q)
        if trade:
            sign = 1 if trade[1]=="buys" else -1
            return _unique(c,"omo",f"maximum full redeposit; reserves change {m[0]*sign}, r={ratio}",
                           sign*m[0]/ratio,_money_effect)
    if ("reserve ratio" in q and "currency" in q and "money supply" in q
            and len(m)==2 and "no excess reserves" in q):
        if "adds" in q and "public increases" in q and q.index("adds") < q.index("public increases"):
            added,cash = m
            return _unique(c,"leakage",f"dM=dC+dD={cash}+({added}-{cash})/({ratio})",
                           cash+(added-cash)/ratio,_cash)
    if ("withdraw" in q and "keeps" in q and ("currency" in q or "cash" in q)
            and "potential" in q and "reserve ratio" in q):
        if len(m)==3:
            if "deposits" not in q or "reserves" not in q or m[0]*ratio!=m[1]:
                return None
        elif len(m)!=1:
            return None
        change = m[-1]*(1-1/ratio)
        return _unique(c,"withdrawal",f"cash +{m[-1]}, full redeposit contraction -{m[-1]}/({ratio})",
                       change,_money_effect)
    if (len(m)==2 and "money-creating potential" in q and "reserves" in q and "deposits" in q
            and "doubles the required ratio" in q and ratio<=F(1,2)):
        balances,reserves=m
        if reserves < 2*ratio*balances:
            return None
        values=(reserves/ratio-balances, reserves/(2*ratio)-balances)
        return _two(c,"headroom",f"additional deposits = {reserves}/r - {balances}, r={ratio} then {2*ratio}",
                    values, rf"{_AMOUNT} to {_AMOUNT}")
    return None


def _consumption(q,c,m,r):
    if len(m)==2 and "break-even" in q and "income" in q:
        match = re.search(r"(?:mpc|marginal propensity to consume) is constant *at (\d+/\d+)",q)
        if match and "break-even" in q[:q.index("$")]:
            propensity = F(match[1])
            if not 0<=propensity<=1:
                return None
            base,income = m
            savings=(income-base)*(1-propensity)
            trace=f"linear consumption; S=({income}-{base})(1-{propensity})"
            if "borrow" in q and savings<=0:
                return _unique(c,"borrowing",trace+"; borrowing=-S",-savings,_cash)
            if "consumed" in q and "saved" in q:
                return _two(c,"consumption",trace+"; C=Y-S",(income-savings,savings),
                            rf"consumption is {_AMOUNT} and {_AMOUNT} is saved")
    if len(m)==4 and "for every" in q and "disposable income" in q:
        savings = re.search(r"for every \$.* increase in disposable income saving increases \$",q)
        if savings:
            share=m[3]/m[2]
            def parse(text):
                z=re.fullmatch(rf"(?:the )?marginal propensity to (save|consume) is ({_N})",text)
                if z:
                    return _num(z[2]) if z[1]=="save" else 1-_num(z[2])
                return None
            return _unique(c,"marginal_saving",f"dS/dY={m[3]}/{m[2]}; MPC+MPS=1",share,parse)
    if len(m)==4 and "marginal propensity to consume" in q and "marginal propensity to save" in q:
        if re.search(r"disposable income.*from \$.* to \$.*expenditures.*from \$.* to \$",q):
            before,after,first,last=m
            mpc = (last-first)/(after-before)
            return _two(c,"propensities",f"MPC=({last}-{first})/({after}-{before}), MPS=1-MPC",
                        (mpc,1-mpc),rf"marginal propensity to consume is ({_N}), marginal propensity to save is ({_N})")
    if len(m)==3 and "personal income" in q and "disposable income" in q:
        if re.search(r"consumption.*\$.*savings.*\$.*\$.*taxes",q):
            c0,s,t=m
            return _two(c,"income",f"Yd={c0}+{s}, Yp=Yd+{t}",(c0+s+t,c0+s),
                        rf"personal income: {_AMOUNT}, disposable income: {_AMOUNT}")
    if len(m)==1 and "loan contracts" in q and "saving to cash balances" in q and len(r)==1:
        f = re.search(r"(one|two|three) quarters? of .* saving to cash balances",q)
        if f:
            cash_share=_num(f[1])/4
            return _unique(c,"savings_split",f"lending={m[0]}*{r[0]}*(1-{cash_share})",
                           m[0]*r[0]*(1-cash_share),_cash)
    if len(m)==1 and "tax cut" in q and "effect on savings" in q:
        rate = re.search(r"marginal propensity to consume is (0?\.\d+)",q)
        if rate:
            saving=m[0]*(1-F(rate[1]))
            return _unique(c,"tax_cut",f"first-round private saving={m[0]}*(1-{rate[1]})",saving,_cash)
    if len(m)==1 and "lump-sum tax" in q and "disposable income" in q and "nnp" in q:
        rate = re.search(r"mps *= *(0?\.\d+)",q)
        if rate and "reduce" in q:
            effect=m[0]*(1/F(rate[1])-1)
            if all(_cash(s) is not None and _cash(s)>=0 for s in c):
                return _unique(c,"tax_multiplier",f"simple closed economy: NNP falls by {m[0]}*(1/{rate[1]}-1)",
                               effect,_cash)
    if ((len(m)==1 and "increases spending" in q and "raises tax" in q and "same amount" in q)
            or (len(m)==2 and m[0]==m[1] and "balanced budget" in q and "taxes" in q)):
        if "nnp" in q or "real gdp" in q:
            return _unique(c,"balanced_budget",f"simple closed economy, lump-sum: dY=(dG-MPC*dT)/(1-MPC)={m[0]}",
                           m[0],_money_effect)
    return None


def _macro(q,c,m,r):
    if len(r)==1 and len(m)==2 and "output" in q and "capital stock" in q and "growth" in q:
        if re.search(r"consumes.*income.*increase in .*capital stock.*output by",q):
            capital,output=m
            save=1-r[0]
        elif re.search(r"saves.*income.*increase in output.*increase in .*capital stock",q):
            output,capital=m
            save=r[0]
        else:
            return None
        return _scalar(c,"growth",f"full reinvestment, no depreciation; g={save}*{output}/{capital}",
                       save*output/capital,"per year")
    if "money" in q and "velocity" in q and "price level" in q:
        if len(m)==2 and "real terms" in q and "deflationary" in q:
            v=re.search(r"velocity of money was ([\d.]+)",q)
            if v and "real terms" in q[:q.index("$")]:
                y,supply=m
                return _two(c,"quantity",f"P=MV/Y={supply}*{v[1]}/{y}; no previous index",
                            (supply*F(v[1])/y,),rf"({_N}), (?:not enough|insufficient) information")
        if "constant" in q or "unchanged" in q:
            if len(r)==1 and "real gnp doubles" in q and "money increase" in q:
                y=2
                money=1+r[0]
            elif len(r)==2 and "real gnp is expanding" in q and "nominal money stock" in q:
                y,money=1+r[0],1+r[1]
            else:
                return None
            change=100*(money/y-1)
            def growth(s):
                if s in ("the price level remains constant","0 percent"):
                    return F(0)
                a=re.fullmatch(rf"the price level (increases|drops) by {_RATE_TEXT}",s)
                b=re.fullmatch(rf"{_RATE_TEXT} (increase|decrease)",s)
                if a:
                    return _num(a[2])*(1 if a[1]=="increases" else -1)
                if b:
                    return _num(b[1])*(1 if b[2]=="increase" else -1)
                return None
            if all("." not in x for x in c):
                return _unique(c,"price_growth",f"V fixed: P factor={money}/({y}), nearest percentage point",
                               _round(change),growth)
    if len(m)==2 and "consumer price index" in q and "basket" in q and "base period" in q:
        if q.index("base period") < q.index("current period"):
            base,now=m
            def index(text):
                if x:=re.fullmatch(rf"equals ({_N}) in the current period",text):
                    return _num(x[1])
                if x:=re.fullmatch(rf"has (risen|fallen) {_RATE_TEXT} from the base to the current period",text):
                    return 100+_num(x[2])*(1 if x[1]=="risen" else -1)
                return None
            return _unique(c,"cpi",f"fixed basket index 100*{now}/{base}",100*now/base,index)
    if len(r)==2 and "nominal income" in q and "real income" in q and "price level" in q:
        signs = re.findall(r"(?:nominal|real) income (rises|falls)",q)
        if len(signs)==2 and q.index("nominal income") < q.index("real income") and all("." not in x for x in c):
            nom,real=[1+x*(1 if d=="rises" else -1) for d,x in zip(signs,r)]
            def inflation(text):
                if x:=re.fullmatch(rf"{_RATE_TEXT} (increase|decrease)",text):
                    return _num(x[1])*(1 if x[2]=="increase" else -1)
                return None
            return _unique(c,"income_deflator",f"nominal/real={nom}/({real}), whole percentage change",
                           _round(100*(nom/real-1)),inflation)
    if len(r)==2 and "productivity" in q and "wage guideline" in q and "inflation" in q:
        return _scalar(c,"unit_cost",f"constant markup: wage growth=(1+{r[0]})*(1+{r[1]})-1",
                       (1+r[0])*(1+r[1])-1)
    if len(m)==2 and len(r)==1 and "loaned" in q and "one year later" in q and "consumer price index rose" in q:
        nom=m[1]/m[0]-1
        real=(1+nom)/(1+r[0])-1
        return _two(c,"fisher",f"one period i={nom}; real=(1+i)/(1+{r[0]})-1",
                    (100*nom,100*real),rf"nominal rate is (-?{_N})%, real rate is (-?{_N})%")
    if len(r)==1 and "real gdp per capita" in q and "double" in q and "a year" in q and 0<r[0]<=1:
        # Nearest integral doubling time. Compare the half-year exactly by squaring.
        y=next((k for k in range(1,101) if (1+r[0])**(2*k+1)>4),None)
        if y:
            return _scalar(c,"doubling",f"nearest t: (1+{r[0]})^t=2",F(y),"years")
    if "capital/output ratio" in q and "annual output" in q and "quarterly output" in q:
        initial=re.search(rf"annual output is ({_N})",q)
        if initial:
            return _scalar(c,"capital_output",f"same capital, flow quartered; ratio=4*{initial[1]}",
                           4*_num(initial[1]))
    return None


# Market signs are changes, not coordinates. Opposing forces have unknown
# relative magnitudes. In particular, cancellation is not the default.
_DIRECTION = {
    "increase":1, "rise":1, "grow":1, "increase by":1, "appreciate":1, "higher":1,
    "decrease":-1, "fall":-1, "drop":-1, "decline":-1, "depreciate":-1, "lower":-1,
    "unchanged":0, "constant":0, "the same":0, "no change":0,
    "uncertain":"?", "ambiguous":"?", "indeterminate":"?"
}
_ACTION = r"(?:increase|decrease|rise|fall|decline|grow|drop|appreciate|depreciate)s?"
_EFFECT = rf"(?:{_ACTION}|(?:is |stay(?:s)? |remain(?:s)? )(?:unchanged|constant|the same|uncertain|ambiguous|indeterminate))"


def _direction(x):
    x=re.sub(r"^(?:is|stays?|remains?) ","",x)
    return _DIRECTION.get(x, _DIRECTION.get(x.removesuffix("s")))


def _directions(text):
    flat=re.sub(r"stays? the same|no change|remains? unchanged", "unchanged", text)
    return tuple(_direction(word) for word in flat.split())


def _sum_sign(a,b):
    if a and b and a != b:
        return "?"
    return a or b


def _outcome(text):
    # Normalize GDP/price language to two axes, preserving mention order.
    s=re.sub(r"\b(?:equilibrium |the |both |will |change in )", "", text)
    s=re.sub(r"\b(?:real gdp|quantity of output)\b","quantity",s)
    s=s.replace("price level","price").replace("price change","price")
    s=re.sub(r"\b(?:and|while|but) ",", ",s).replace(", , ",", ")
    s=s.replace(" , ", ", ").replace("remain same","remain the same").replace("stays same","stays the same")
    noun=r"(price|quantity)"
    jointly=re.fullmatch(rf"{noun}, {noun} ({_EFFECT})",s)
    if jointly and jointly[1]!=jointly[2]:
        return _direction(jointly[3]), _direction(jointly[3])
    info={}
    for clause in s.split(", "):
        m=re.fullmatch(rf"{noun} ({_EFFECT})",clause)
        inverse=re.fullmatch(rf"({_ACTION}) {noun}",clause)
        if m:
            concept,word=m.groups()
        elif inverse:
            word,concept=inverse.groups()
        else:
            return None
        if concept in info:
            return None
        info[concept]=_direction(word)
    if set(info)=={"price","quantity"}:
        return info["price"], info["quantity"]
    return None


def _market(q,c):
    if (control:=re.search(r"\bprice (ceiling|floor)\b.{0,70}?\b(above|below) (?:the )?equilibrium",q)):
        if q.count("price ceiling")+q.count("price floor")!=1 or re.search("black market|evad|rationing",q):
            return None
        side=1 if control[1]=="floor" else -1
        gap=1 if control[2]=="above" else -1
        binding=side==gap
        state=("surplus" if gap>0 else "shortage") if binding else "unchanged"

        def condition(text):
            z=re.fullmatch(r"(?:there (?:will|would) be )?a (surplus|shortage)(?: created)?(?: of [a-z ]+)?",text)
            if z:
                return z[1]
            if re.fullmatch(r"(?:there (?:will|would) be )?no change in the (?:amount|quantity) of [a-z ]+ demanded or supplied",text):
                return "unchanged"
            return None
        return _unique(c,"control",f"competitive {control[1]} {control[2]} market clearing price, "
                       f"binding={binding}; demand slopes down, supply up",state,condition)

    d=s=0
    vertical=False
    shift = re.search(r"aggregate (demand|supply) curve shifts? (?:to the )?(right|left)",q)
    simultaneous=re.search(r"\bboth (?:short-run )?(?:aggregate )?(supply|demand) and (?:aggregate )?"
                           r"(demand|supply) (increase|decrease)",q)
    pair=re.search(r"\b(demand|supply) for ([a-z]+) (increases|decreases) simultaneously with "
                   r"an? (increase|decrease) in (?:the )?(demand|supply) of \2\b",q)
    relation=re.search(r"price of [a-z ]{1,54}(?:, | which is )?a (?:close )?(substitute|complement)"
                       r"(?: good| for [a-z]+)?,? (?:is )?(rises|falls|rising|falling)",q)
    income=re.search(r"\b(normal|inferior) good\b.*?\b(increase|decrease) in (?:household |consumer )?income",q)
    if shift and "equilibrium" in q and q.count("shift")==1:
        direction=1 if shift[2]=="right" else -1
        if shift[1]=="demand":
            d=direction
        else:
            s=direction
        vertical=bool(re.search(r"(?:classical|vertical|long-run) aggregate supply",q))
        if "horizontal" in q or (vertical and s):
            return None
    elif simultaneous and simultaneous[1]!=simultaneous[2]:
        d=s=_direction(simultaneous[3])
    elif pair and pair[1]!=pair[5]:
        d,s=(_direction(pair[3]),_direction(pair[4]))
        if pair[1]=="supply":
            d,s=s,d
    elif relation:
        d=(1 if relation[1]=="substitute" else -1)*(1 if relation[2] in ("rises","rising") else -1)
        if "at the same time" in q:
            if not re.search(r"to (increase|decrease) [a-z ]{1,30} production",q):
                return None
            s=1 if "to increase" in q else -1
    elif income:
        d=(1 if income[1]=="normal" else -1)*_direction(income[2])
    elif "price" in q and "equilibrium" in q and "fertilizer" in q:
        expected = re.search(r"consumers expect the price .*? to be (lower|higher) in the near future",q)
        cost = re.search(r"price of (?:seed|inputs?).*? (fall|rise)",q)
        if not expected or not cost:
            return None
        d,s=_direction(expected[1]), -_direction(cost[1])
    elif "technology makes production" in q and "exports" in q:
        if not (shock := re.search(r"technology makes production (less|more) expensive .*?exports (increase|decrease)",q)):
            return None
        d,s=_direction(shock[2]), 1 if shock[1]=="less" else -1
    elif "real gross domestic product" in q and "price level" in q and "recession" in q:
        changes=re.search(r"(decrease|increase) taxes .*? and (decrease|increase) spending",q)
        if not changes or changes[1]==changes[2]:
            return None
        d=_direction(changes[2])
    else:
        return None

    out=(_sum_sign(d,-s),0 if vertical else _sum_sign(d,s))
    def parse(text):
        m=re.fullmatch(r"(demand|supply) (rises|falls), (increasing|decreasing) the price and "
                       r"(increasing|decreasing) the quantity",text)
        if m and ((m[1]=="demand" and d and not s) or (m[1]=="supply" and s and not d)):
            if _direction(m[2])==(d or s):
                return tuple(1 if word=="increasing" else -1 for word in (m[3],m[4]))
        if "certainty" in q and "?" in out:
            m=re.fullmatch(r"(?:the )?(price level|real gdp) will (increase|decrease)",text)
            if m:
                return (_direction(m[2]),"?") if m[1]=="price level" else ("?",_direction(m[2]))
        return _outcome(text)
    return _unique(c,"shocks",f"shifts D={d}, S={s}; P sign(D-S), "
                   f"Q {'fixed' if vertical else 'sign(D+S)'}, opposite influences unresolved",out,parse)


def _demand_shifts(q,c):
    shift=re.search(r"\b(aggregate demand|market demand|supply) curve(?: for [a-z]+)?"
                    r"(?: (?:will|would))?(?: (?:to )?shift)? to (?:the )?(left|right)",q)
    if shift is None or "shift" not in q:
        return None
    wanted=1 if shift[2]=="right" else -1
    if shift[1]=="aggregate demand":
        slopes={"government spending":1,"consumer confidence":1,"wealth of consumers":1,
                "income taxes":-1,"personal income tax rates":-1,"interest rates":-1,
                "supply of money":1,"money supply":1,"savings":-1,"foreign income":1}
        mechanism="Yd=C+I+G+NX; spending increases AD, taxes reduce consumption, rates restrain investment"
    elif shift[1]=="market demand" and "for labor" in q:
        slopes={"number of firms":1, "marginal product of labor":1,"price of output":1,
                "price of the good which the labor is producing":1,
                "demand for the good which the labor is producing":1}
        mechanism="sum labor demand over firms; value marginal product = price * physical marginal product"
    elif shift[1]=="supply":
        slopes={"input costs":-1, "cost of labor":-1, "cost of production":-1, "number of sellers":1}
        if "textbooks" in q or "books" in q:
            slopes.update({"printing costs":-1, "price of paper":-1, "cost of labor for bookbinding":-1})
        mechanism="marginal production costs shift supply in the opposite direction"
    else:
        return None

    def impact(text):
        a=re.fullmatch(r"(?:an? )?(increase|decrease) in (?:the )?(.+)",text)
        b=re.fullmatch(r"(?:the )?(.+) (increases|decreases)",text)
        if a or b:
            direction,name=a.groups() if a else b.groups()[::-1]
            return slopes.get(name,0)*_direction(direction)
        if shift[1]=="aggregate demand":
            if m:=re.fullmatch(r"(appreciation|depreciation) in the international value of the [a-z]+",text):
                return 1 if m[1]=="depreciation" else -1
            if m:=re.fullmatch(r"(?:business )?firms expect (lower|higher) sales in the future",text):
                return _direction(m[1])
        return None
    return _unique(c,"curve_shift",mechanism,wanted,impact)


def _stabilize(q,c):
    """Sign of expenditure impulses in the elementary short-run IS/LM model."""
    gap=re.search(r"\b(recession(?:ary)?|inflationary|expansionary) (?:gap|is|calls)",q)
    if gap and "fiscal polic" in q:
        target=1 if gap[1].startswith("recession") else -1
        def impulse(text):
            text=text.removeprefix("the government ").replace("government spending","spending")
            fiscal=re.fullmatch(r"(increase|decrease) (spending|taxes)\. (increase|decrease) (increase|decrease)",text)
            if q.endswith("fiscal policy real gdp unemployment") and fiscal:
                effect=_direction(fiscal[1])*(1 if fiscal[2]=="spending" else -1)
                if _direction(fiscal[3])==effect and _direction(fiscal[4])==-effect:
                    return effect
            elif a:=re.fullmatch(r"(increases?|decreases?|reduces?) (spending|taxes) and "
                                 r"(increases?|decreases?|reduces?) (spending|taxes)",text):
                if a[2]!=a[4]:
                    x=1 if a[1].startswith("increase") else -1
                    y=1 if a[3].startswith("increase") else -1
                    if x!=y:
                        return x if a[2]=="spending" else y
            elif b:=re.fullmatch(r"(?:calls for .*? to )?run a (deficit|surplus)",text):
                return 1 if b[1]=="deficit" else -1
            return None
        return _unique(c,"fiscal_gap","reinforcing instruments; dG > 0 or dT < 0 raises AD and "
                       "short-run GDP, lowers unemployment",target,impulse)

    if "fiscal policy monetary policy" in q and ("inflation" in q or "recession" in q):
        if ("inflation" in q)==("recession" in q):
            return None
        target=-1 if "inflation" in q else 1
        def both(text):
            m=re.fullmatch(r"(increase|decrease) (taxes|spending) (.*)",text)
            if not m:
                return None
            sign=_direction(m[1])*(1 if m[2]=="spending" else -1)
            return sign if sign==_monetary(m[3]) else None
        return _unique(c,"coordinated","same direction for fiscal expenditure and liquidity changes",target,both)

    if "money supply" in q and ("tool used" in q or "as a result of" in q):
        m=re.search(r"(increase|decrease) (?:the )?money supply|money supply will (increase|decrease)",q)
        if m:
            return _unique(c,"instruments","Fed buys assets or lowers reserve/cost requirements to expand money",
                           _direction(m[1] or m[2]),_monetary)
    if "federal funds rate" in q and "open market" in q and "money supply" in q and "aggregate demand" in q:
        if not (m:=re.search(r"funds rate must be (increased|decreased)",q)):
            return None
        d=1 if m[1]=="decreased" else -1
        def moves(text):
            z=re.fullmatch(r"(buy|sell) bonds (increases?|decreases?) (increases?|decreases?) "
                           r"(unemployment|inflation)",text)
            if z:
                return (1 if z[1]=="buy" else -1,_direction(z[2]),_direction(z[3]),
                        1 if z[4]=="unemployment" else -1)
            return None
        return _unique(c,"policy_chain","funds rate moves opposite reserves; liquidity -> AD -> output",
                       (d,d,d,d),moves)
    if "keynesian" in q and "money supply" in q and (m:=re.search(r"(increase|decrease) in the money supply",q)):
        d=_direction(m[1])
        def channel(text):
            a=re.fullmatch(r"(raise|lower) interest rates which would (encourage|discourage) borrowing "
                           r"and therefore (increase|reduce|decrease) spending",text)
            if a:
                return 1 if a[1]=="raise" else -1, 1 if a[2]=="encourage" else -1, 1 if a[3]=="increase" else -1
            return None
        return _unique(c,"liquidity","rates inverse to liquidity; borrowing and spending inverse to rates",
                       (-d,d,d),channel)
    return None


def _monetary(text):
    if m:=re.fullmatch(r"(?:an? )?(lower|higher|increase in|decrease in|increase|decrease) "
                       r"(?:the )?(?:required )?(?:reserve ratio|discount rat(?:e|io))",text):
        return -1 if m[1].startswith(("higher","increase")) else 1
    if m:=re.fullmatch(r"(buy|sell)(?:ing)? (?:government|treasury) (?:bonds|securities)(?: to .+)?",text):
        return 1 if m[1]=="buy" else -1
    return None


def _policy_axes(q,c):
    if (m:=re.search(r"(expansionary|contractionary) fiscal policy",q)) and "domestic interest rates" in q and "international value" in q:
        d=1 if m[1]=="expansionary" else -1
        def exchange(text):
            z=re.fullmatch(r"interest rates (increase|decrease) and the [a-z]+ (appreciates|depreciates)",text)
            return (_direction(z[1]),_direction(z[2])) if z else None
        return _unique(c,"fiscal_fx","borrow to finance spending; higher interest attracts capital under floating FX",
                       (d,d),exchange)
    if (m:=re.search(r"(increase|decrease) in the federal deficit",q)) and q.endswith(
            "demand for loanable funds real interest rate investment spending"):
        d=_direction(m[1])
        return _unique(c,"crowding","private investment crowded out by higher rate as demand for borrowing rises",
                       (d,d,-d),_directions)
    if (m:=re.search(r"(expansionary|contractionary) monetary policy",q)) and q.endswith(
            "aggregate demand output price level") and "short run" in q:
        d=1 if m[1]=="expansionary" else -1
        return _unique(c,"monetary","short run, rising SRAS; liquidity and AD move together", (d,d,d),_directions)
    if q.endswith("short-run gdp short-run price level long-run gdp long-run price level") and "full employment" in q:
        if m:=re.search(r"(decline|increase|decrease) in aggregate demand",q):
            d=_direction(m[1])
            return _unique(c,"horizons","short-run upward supply; flexible long-run adjustment restores potential",
                           (d,d,0,d),_directions)
    if q.endswith("u.s. net exports value of dollar value of yen") and "japanese economy" in q:
        d=1 if "expands" in q else -1 if "recession" in q else 0
        if d and "fixed" not in q:
            return _unique(c,"foreign_income","foreign income raises imports and demand for seller currency; "
                           "bilateral FX signs are opposite", (d,d,-d),_directions)
    if "interest rates" in q and "currency" in q:
        m=re.search(r"interest rates (rise|fall) relatively more in country ([a-z]) than in country ([a-z]) "
                    r"then the value of country ([a-z])'s currency will$",q)
        if m and m[2]!=m[3] and m[4] in (m[2],m[3]):
            d=_direction(m[1])*(1 if m[2]==m[4] else -1)
            return _unique(c,"relative_interest","isolated interest differential, floating exchange, mobile capital",
                           d,_direction)
    if "demand for" in q and ("supply of" in q or "foreign goods" in q):
        fx=re.search(r"demand for ([a-z]+) (rises|falls) while the supply of \1 (rises|falls)",q)
        trade=re.search(r"demand for our exports (rises|falls) while our tastes for foreign goods (rises|falls)",q)
        if fx and fx[1] in ("dollars","yen","euros","pounds"):
            symbol=fx[1].removesuffix("s")
            d,s=map(_direction,fx.groups()[1:])
        elif trade and all("dollar" in t or "exchange" in t or "foreign" in t for t in c):
            symbol="dollar"
            d,s=map(_direction,trade.groups())
        else:
            return None
        price=_sum_sign(d,-s)
        def fx_move(text):
            x=re.fullmatch(rf"(?:the )?(?:value of the )?{symbol} will (?:tend to )?(appreciate|depreciate)",text)
            if x:
                return _direction(x[1])
            return None
        return _unique(c,"currency_shifts",f"FX demand {d}, supply {s}; price sign(D-S)",price,fx_move)
    return None


def _firm(q,c):
    if "average variable cost" in q or "average total cost" in q:
        if "marginal cost" in q and ("intersect" in q or "relationship" in q):
            average="avc" if "average variable cost" in q else "atc"
            def intersection(text):
                x=text.replace("average variable cost","avc").replace("average total cost","atc")
                x=x.replace("marginal cost","mc").replace(" curve","").replace("the ","")
                z=re.fullmatch(r"(?:(atc|avc|mc) intersects (atc|avc|mc) at )?"
                               r"(minimum|maximum|midpoint)(?: point)? of (atc|avc|mc)",x)
                if z and (not z[1] or {z[1],z[2]}=={average,"mc"}):
                    return z[3],z[4]
                return None
            return _unique(c,"average_cost",f"d{average}/dQ=(MC-{average})/Q; U-shaped cost",
                           ("minimum",average),intersection)
    if ("perfectly competitive" in q and "long run" in q and
            (m:=re.search(r"price is (?:currently )?(above|below) (?:the [a-z' ]+|minimum )?(?:atc|average total cost)",q))):
        entry=1 if m[1]=="above" else -1
        def industry(text):
            z=re.fullmatch(r"(?:the )?(industry|price|market equilibrium quantity) "
                           r"(expands|contracts|rises|falls) as firms (enter|exit) the (?:industry|market)",text)
            if z:
                adjustment=1 if z[2] in ("expands","rises") else -1
                return (1 if z[3]=="enter" else -1, adjustment*(-1 if z[1]=="price" else 1))
            return None
        return _unique(c,"entry","economic profit attracts entry, raising supply and lowering price",
                       (entry,entry),industry)
    if "marginal fixed cost" in q and "marginal variable cost" in q and "marginal total cost" in q:
        # Derivative of a constant is zero. Check candidate equalities against
        # arbitrary marginal variable cost through two distinct values.
        def valid(text):
            assertions=[s.strip() for s in text.split(",")]
            names=set()
            for assertion in assertions:
                terms=[a.strip() for a in assertion.split("=")]
                if len(terms)<2 or not set(terms)<={"mfc","mvc","mc","0"}:
                    return False
                names.update(terms)
                for t in (0,1):
                    v={"mfc":0,"mvc":t,"mc":t,"0":0}
                    if len({v[a] for a in terms})>1:
                        return False
            return len(names)==4
        return _unique(c,"cost_identity","FC constant, dVC/dQ=dTC/dQ; verify affine identities at 0 and 1",
                       True,valid)
    if "short run" in q and "short-run cost curves" in q:
        shock=re.search(r"price of capital (increases|decreases)",q)
        if shock and "labor and capital" in q:
            def costs(text):
                match=re.fullmatch(r"(?:the )?(average fixed|average total|average variable|marginal) cost and "
                                   r"(average fixed|average total|average variable|marginal) cost curves "
                                   r"will shift (upward|downward)",text)
                if match:
                    return tuple(sorted(match.groups()[:2]))+(1 if match[3]=="upward" else -1,)
                return None
            return _unique(c,"fixed_capital","capital fixed in short run; dAFC=dATC=K*dRental/Q",
                           ("average fixed","average total",_direction(shock[1])),costs)
    if "monopoly" in q and ("socially optimal" in q or "allocative efficient" in q):
        def efficient(text):
            x=text.replace("the ","").replace(" curve","")
            eq=re.fullmatch(r"(demand|price|marginal cost) (?:equals|intersects) (demand|price|marginal cost)",x)
            if eq and (eq[1]=="marginal cost") != (eq[2]=="marginal cost"):
                return True
            return bool(re.fullmatch(r"deadweight loss (?:in this market )?would decrease",x))
        return _unique(c,"allocation","no external costs; marginal willingness to pay=P=MC eliminates DWL",
                       True,efficient)
    if "competitive" in q and "demand for labor" in q and "determined" in q:
        def factors(text):
            x=text.replace("the ","").replace("(physical) ","")
            return tuple(sorted(x.split(" and ")))
        return _unique(c,"labor_demand","price-taking firm: marginal revenue product = output price * MPL",
                       ("marginal product of labor","output price"),factors)
    if "least-cost combination" in q and "labor" in q and "capital" in q:
        def tangent(text):
            eq=re.search(r"marginal product of (labor|capital) divided by the price of (labor|capital) "
                         r"(?:is equal to|equals) the marginal product of (labor|capital) divided by the "
                         r"price of (labor|capital)$",text)
            return bool(eq and eq[1]==eq[2] and eq[3]==eq[4] and eq[1]!=eq[3])
        return _unique(c,"tangency","interior constrained cost minimum requires MPL/w=MPK/r",True,tangent)
    if "bilateral monopoly" in q:
        def sides(text):
            if re.fullmatch(r"a (?:monopsony buys from a monopoly|monopoly sells to a monopsony)",text):
                return 1,1
            z=re.search(r"(?:one|a single) (seller|buyer) (?:faces|and) (?:one|a single) (buyer|seller)$",text)
            if z and z[1]!=z[2] and "," not in text:
                return 1,1
            return None
        return _unique(c,"market_structure","monopoly on supply and monopsony on demand", (1,1),sides)
    if re.search(r"(?:characteristic of|true about) (?:a |the )?(?:monopolistic|perfect) competition",q):
        differentiated="monopolistic" in q
        long_run="long run" in q
        def property_holds(text):
            if re.fullmatch(r"(?:firms produce )?(?:a )?(?:identical|homogeneous) products?",text):
                return not differentiated
            if re.fullmatch(r"(?:firms produce )?differentiated products?",text):
                return differentiated
            if re.fullmatch(r"(?:firms are )?price takers",text):
                return not differentiated
            if re.fullmatch(r"(?:firms have )?excess capacity",text):
                return differentiated
            if long_run and re.fullmatch(r"zero economic profits?",text):
                return True
            if re.fullmatch(r"firms can freely enter and exit the market",text):
                return True
            return False
        return _unique(c,"competition",f"free entry; differentiated={differentiated}; long run={long_run}; "
                       "symmetric monopoly competition operates below efficient scale",True,property_holds)
    return None


def _definitions(q,c):
    if "natural rate of unemployment" in q:
        def components(text):
            elements=re.fullmatch(r"(?:only )?includes (?:only )?([a-z, ]+) unemployment",text)
            if elements:
                names=set(re.findall(r"(?:frictional|structural|cyclical)",elements[1]))
                return names=={"structural","frictional"} and "not" not in text
            return bool(re.fullmatch(r"(?:there is )?no cyclical unemployment",text))
        return _unique(c,"natural_rate","unemployment = structural + frictional + cyclical; cyclical gap 0",
                       True,components)
    if "phillips curve" in q and "short-run" in q and "long-run" in q:
        def slopes(text):
            parts=re.findall(r"(short|long)-run phillips curve is (downward sloping|upward sloping|vertical|horizontal)",text)
            if len(parts)==2 and len(dict(parts))==2:
                return dict(parts)["short"],dict(parts)["long"]
            return None
        return _unique(c,"phillips","fixed expectations imply inverse short-run relation; "
                       "long-run unemployment at natural rate",("downward sloping","vertical"),slopes)
    if "aggregate supply curve" in q and "long-run" in q and "short-run" in q:
        def wage_lag(text):
            x=re.fullmatch(r"(short|long)-run aggregate supply is (upward sloping|vertical|horizontal|downward sloping) "
                           r"as nominal wages (do not )?quickly respond to price level changes",text)
            if x:
                return (x[1]=="short" and x[2]=="upward sloping" and bool(x[3])) or (
                    x[1]=="long" and x[2]=="vertical" and not x[3])
            return False
        return _unique(c,"wages","short-run nominal rigidity versus long-run neutral nominal changes",True,wage_lag)
    if re.search(r"\b(?:as|aggregate supply) curve in the long run",q):
        return _unique(c,"neutrality","real potential independent of nominal price level","vertical",
                       lambda t:t.removeprefix("always ").removesuffix(" in the long run"))
    if "production" in q and "possibilit" in q:
        if "opportunity cost is constant" in q:
            def slope(text):
                z=re.search(r"straight (?:diagonal )?line sloping (upward|downward) from (left|right) to (right|left)",text)
                if z and z[2]!=z[3]:
                    return (1 if z[1]=="upward" else -1)*(1 if z[2]=="left" else -1)
                return None
            return _unique(c,"frontier","constant positive opportunity cost = negative, constant dY/dX",-1,slope)
        if "concave to the origin" in q:
            return _unique(c,"mrt","concavity implies increasing absolute slope = rising opportunity cost",
                           True,lambda s: bool(re.fullmatch(r"(?:of the law of )?increasing (?:opportunity )?costs?",s)))
    if (m:=re.match(r"(normal|inferior) goods",q)) and "always" in q:
        sign="positive" if m[1]=="normal" else "negative"
        return _unique(c,"income_elasticity","income elasticity sign = sign(dQ/dI) for Q,I positive",
                       sign+" income elasticity",str)
    return None


def _business(q,c,m,r):
    if len(m)==3 and not r and "fixed cost" in q and "break even" in q and "sales revenue" in q:
        if re.search(r"sells .*? for \$.*?cost is \$.*fixed cost of \$",q):
            price,variable,fixed=m
            if price>variable and (qty:=fixed/(price-variable)).denominator==1:
                return _two(c,"break_even",f"units={fixed}/({price}-{variable}), revenue units*{price}",
                            (qty,qty*price),rf"({_N}) units and {_AMOUNT}")
    if len(m)==3 and not r and "total variable costs" in q and "total fixed costs" in q:
        v=re.search(rf"charge {_AMOUNT} per ([a-z]+) to ([a-z]+) (\d+) \2s per day",q)
        if v and "profit maximizer" in q and q.index("total variable")<q.index("total fixed"):
            p,vc,fc=m
            volume=int(v[4])
            if p*volume==vc:
                return None
            activity=volume if p*volume>vc else 0
            profit=(p*volume-vc if activity else 0)-fc
            def plans(text):
                a=re.fullmatch(rf"[a-z]+ should (?:{v[3]} (\d+) {v[2]}s per day|shut down in the short run), "
                               rf"with economic (losses|profits) of {_AMOUNT}",text)
                if a:
                    return int(a[1] or 0),_num(a[3])*(1 if a[2]=="profits" else -1)
                return None
            return _unique(c,"shutdown",f"given optimal active quantity; max(-{fc},{volume}*{p}-{vc}-{fc})",
                           (activity,profit),plans)
    if len(m)==3 and "values" in q and "time at" in q and "willing to pay" in q and "negotiate a price" in q:
        h=[int(_num(x)) for x in re.findall(rf"\b({_COUNT}) hours",q)]
        if len(h)>1 and len(set(h))==1:
            cost=m[0]*h[0]
            ps=m[2]-cost
            cs=m[1]-m[2]
            def difference(text):
                z=re.fullmatch(rf"(?:the )?difference between (?:consumer and producer|producer and consumer) surplus is {_AMOUNT}",text)
                if z:
                    return _num(z[1])
                if text=="consumer surplus equals producer surplus":
                    return F(0)
                return None
            return _unique(c,"surplus",f"PS={m[2]}-{cost}, CS={m[1]}-{m[2]}; absolute difference",
                           abs(ps-cs),difference)
    if len(m)==1 and "price-taker" in q and "maximum" in q and "profit" in q:
        cost=re.search(rf"total cost *= *({_N})q\^2 *\+ *({_N})q *\+ *({_N})",q)
        if cost:
            a,b,k=map(_num,cost.groups())
            n=max(F(0),(m[0]-b)/(2*a))
            return _scalar(c,"profit",f"concave: MC=2*{a}Q+{b}=P={m[0]}, Q={n}; FC={k}",
                           (m[0]-b)*n-a*n*n-k)
    if len(m)==3 and "profit" in q and "output is zero" in q and "maximized" in q:
        if re.search(rf"\\pi *= *- *{_AMOUNT} *\+ *{_AMOUNT} *q *- *{_AMOUNT} *q\^2\b",q):
            k,b,a=m
            def vertex(text):
                z=re.fullmatch(rf"a\) (loss|profit) of {_AMOUNT}, b\) q *= *({_N})",text)
                if z:
                    return _num(z[2])*(-1 if z[1]=="loss" else 1),_num(z[3])
                return None
            return _unique(c,"vertex",f"p(0)=-{k}; p'={b}-2*{a}Q, p''<0",(-k,b/(2*a)),vertex)
    if "price discrimination" in q and q.startswith("quantity price") and len(m)==1:
        match=re.match(r"quantity price ([0-9 ]+)if total costs at the optimal output of (\d+) units",q)
        if match and "without" in q and "with price discrimination" in q and q.index("without")<q.rindex("with price discrimination"):
            a=list(map(int,match[1].split()))
            n=int(match[2])
            if len(a)==2*n and 1<=n<=32 and a[::2]==list(range(1,n+1)):
                prices=a[1::2]
                if prices==sorted(prices,reverse=True):
                    return _two(c,"pricing",f"quantity {n}: uniform revenue={n}*{prices[-1]}, "
                                f"first degree={sum(prices)}, cost={m[0]}",
                                (n*prices[-1]-m[0],sum(prices)-m[0]),rf"{_AMOUNT} and {_AMOUNT}")
    return None


def _account(q,c,m,r):
    if len(m)==1 and not r and "inventory and prepaid expenses" in q and "current liabilities" in q:
        z=re.search(r"current ratio of (\d+)-to-(\d+) and a quick ratio of (\d+)-to-(\d+)",q)
        if z:
            a,b,d,e=map(F,z.groups())
            if a/b>=d/e:
                def dollars(x):
                    return _num(x.removeprefix("$")) if re.fullmatch(rf"\$?{_N}",x) else None
                return _unique(c,"liquidity",f"current assets less quick assets={m[0]}*({a}/{b}-{d}/{e})",
                               m[0]*(a/b-d/e),dollars)
    if "reported pretax income" in q and "correct pretax income" in q and len(m)>=2:
        signs={"ending inventory":1,"beginning inventory":-1,"sales revenue":1,
               "depreciation expense":-1,"cost of goods sold":-1,"supplies expense":-1}
        errors=re.findall(rf"({'|'.join(signs)}) {_AMOUNT} (overstated|understated)",q)
        if len(errors)==len(m)-1 and m[1:]==tuple(_num(e[1]) for e in errors):
            deltas=[signs[k]*_num(x)*(1 if d=="understated" else -1) for k,x,d in errors]
            return _unique(c,"audit",f"income={m[0]}+adjustments {deltas}",m[0]+sum(deltas),_cash)
    if "split" in q and "after the split" in q and "par value" in q and not r:
        split=re.search(r"split .*?stock (\d+) for (\d+)",q)
        old=re.search(rf"prior to .*?shares of {_AMOUNT} par value",q)
        if split and old and "par value" in q.split("after the split")[-1]:
            a,b=map(F,split.groups())
            par=_num(old[1])
            def after(text):
                x=re.fullmatch(rf"(?:was )?(increased to|reduced to|remained at) {_AMOUNT}",text)
                if x:
                    new=_num(x[2])
                    if x[1]==("increased to" if new>par else "reduced to" if new<par else "remained at"):
                        return new
                return None
            return _unique(c,"split",f"par per share={par}*{b}/{a}",par*b/a,after)
    if len(m)==6 and "inventory" in q and "turn" in q and "number of units" in q:
        units=[_num(x) for x in re.findall(rf"({_N}) items",q)]
        if len(units)==3 and q.count("selling price of")==2 and "net sales" in q:
            a,b,d,e,f,g=m
            x,y,z=units
            return _two(c,"turnover",f"annual flow/mean inventory; flows {(f,g,z)}, "
                        f"opening {(a,b,x)}, closing {(d,e,y)}",
                        (2*f/(a+d),2*g/(b+e),2*z/(x+y)),rf"({_N}), ({_N}), ({_N})")
    if "depreciation" in q and len(m)==2 and not r:
        n=re.search(r"(?:after|lasts for) (\d+) years",q)
        if n and m[0]>=m[1]:
            t=int(n[1])
            dep=(m[0]-m[1])/t
            if "annual rate of depreciation" in q and "straight line" in q:
                return _two(c,"straight",f"depreciation=({m[0]}-{m[1]})/{t}; annual fraction of original cost",
                            (dep,_round(100*dep/m[0],1)),rf"{_AMOUNT} per year and ({_N})%")
            if "scrap value" in q and "each year" in q and "current accounts" in q:
                return _scalar(c,"replacement",f"straight-line assumption, ({m[0]}-{m[1]})/{t}",dep,"per year")
    if len(m)==1 and "floor space" in q and "share" in q and "total overhead" in q:
        areas=re.findall(rf"({_N}) sq\. ft\.",q)
        if len(areas)==2 and "occupied" in q:
            a,b=map(_num,areas)
            if a<=b:
                return _unique(c,"overhead",f"area share={a}/{b}, overhead={m[0]}",m[0]*a/b,_cash)
    if len(m)==1 and len(r)==1 and "salary" in q and "beginning" in q and "rise amounted" in q:
        before=m[0]/r[0]
        return _two(c,"raise",f"before={m[0]}/({r[0]}), add rise",
                    (_round(before,2),_round(before+m[0],2)),rf"{_AMOUNT}, {_AMOUNT}")
    if len(m)==2 and len(r)==1 and "commission" in q and "total income" in q and "for each" in q:
        qty=re.search(r"sells (\d+) ([a-z]+)s and \$",q)
        if qty and ("for each "+qty[2]+" ") in q and "worth" in q:
            return _unique(c,"sales_pay",f"unit pay {m[0]}*{qty[1]} + commission {m[1]}*{r[0]}",
                           m[0]*int(qty[1])+m[1]*r[0],_cash)
    if len(m)==3 and len(r)==2 and "cash price" in q and "installment price" in q:
        payments=re.search(r"down and (\d+) payments of \$",q)
        if payments and "excise tax" in q and "sales tax" in q and "costing" in q:
            cash=_round(m[0]*(1+r[0])*(1+r[1]),2)
            return _two(c,"installments",f"excise then sales tax {r} on {m[0]}; {m[1]}+{payments[1]}*{m[2]}",
                        (cash,m[1]+int(payments[1])*m[2]),rf"cash price: {_AMOUNT}, installment price: {_AMOUNT}")
    if len(m)==1 and len(r)==2 and "should receive" in q and "partner" in q and sum(r)==1:
        parties=re.findall(r"([a-z]+) should receive \d+%",q)
        if len(set(parties))==len(parties)==2:
            return _two(c,"profit_sharing",f"profit={m[0]}, shares={r}",tuple(m[0]*v for v in r),
                        rf"{parties[0]}: {_AMOUNT}, {parties[1]}: {_AMOUNT}")
    if len(m)==3 and len(r)==1 and "respectively" in q and "investment" in q and (
            "equally" in q or "1/2 of the balance" in q):
        pair=re.match(r"([a-z.0-9 ]{1,40}) and ([a-z.0-9 ]{1,40}?) (?:have )?invested ",q)
        if pair and "after" not in q.split("investment")[-1]:
            names=tuple(k.split()[-1] for k in pair.groups())
            if names[0]==names[1] or not all(name.isalnum() for name in names):
                return None
            interest=(m[0]*r[0],m[1]*r[0])
            shares=tuple(x+(m[2]-sum(interest))/2 for x in interest)
            def allocation(text):
                entries=re.findall(rf"\b([a-z0-9]+)(?:'s share(?: was|:)| receives) {_AMOUNT}",text)
                if len(entries)==2 and set(dict(entries))==set(names):
                    return tuple(_num(dict(entries)[name]) for name in names)
                return None
            return _unique(c,"capital_shares",f"allowance={interest}, split residual of {m[2]} equally",
                           shares,allocation)
    return None


def _securities(q,c,m,r):
    if len(r)==2 and not m and "market treynor ratio" in q:
        if "market portfolio" in q and "risk-free" in q and q.index("market portfolio")<q.index("risk-free"):
            return _scalar(c,"treynor",f"market beta=1; ({r[0]}-{r[1]})/1",r[0]-r[1])
    if "option" in q and "shares" in q and "average price" in q and len(r)==1:
        marks=re.search(rf"high .*?was ({_MIX}|{_N}) and .*?low was ({_MIX}|{_N})",q)
        if marks and "price per share" in q:
            high,low=map(_num,marks.groups())
            if high>=low:
                return _scalar(c,"midpoint",f"high-low midpoint ({high}+{low})/2 * {r[0]}",
                               (high+low)*r[0]/2,"per share")
    if len(m)==1 and "exercised" in q and "profit" in q and "option" in q and not r:
        strike=re.search(rf"right to buy (\d+) shares at ({_MIX}|{_N})",q)
        exit_price=re.search(rf"sold .*? same day for ({_MIX}|{_N})\.",q)
        if strike and exit_price and "fee" not in q:
            n=int(strike[1])
            k,x=_num(strike[2]),_num(exit_price[1])
            return _unique(c,"exercise",f"realized profit={n}*({x}-{k})-{m[0]}",n*(x-k)-m[0],_cash)
    if len(m)==2 and not r and "loss per share" in q and "total loss" in q and "broker" not in q:
        n=re.search(r"purchased (\d+) shares",q)
        if n and m[1]<m[0] and "sold" in q and q.count("per share")>=3:
            amount=m[0]-m[1]
            def loss(text):
                a=re.fullmatch(rf"{_AMOUNT} per share, (?:total loss )?{_AMOUNT}(?: total loss)?",text)
                if a and text.count("total loss")==1:
                    return tuple(_num(x) for x in a.groups())
                return None
            return _unique(c,"stock_loss",f"loss per share={m[0]}-{m[1]}, shares={n[1]}",
                           (amount,amount*int(n[1])),loss)
    if len(m)==1 and len(r)==1 and "annual income" in q and "total wealth" in q and "expected" in q:
        return _scalar(c,"wealth",f"permanent level income, end-year perpetuity={m[0]}/({r[0]})",m[0]/r[0])
    if len(m)==1 and len(r)==3 and "dividend" in q and "forever" in q and "fair value" in q:
        high,steady,discount=r
        n=re.search(rf"next ({_COUNT}) years",q)
        if n and "current year" in q and discount>steady and q.index("forever")<q.index("return"):
            years=int(_num(n[1]))
            if 0<years<=100:
                a=(1+high)/(1+discount)
                cash=sum(m[0]*a**k for k in range(1,years+1))
                terminal=m[0]*a**years*(1+steady)/(discount-steady)
                return _scalar(c,"two_stage",f"current dividend {m[0]}, {years} years growing at {high}, "
                               f"then Gordon growth {steady}; required return {discount}",cash+terminal)
    return None


def infer(question: str, choices: tuple[str,...]) -> Result | None:
    if (not isinstance(question,str) or not 1<=len(question)<=620 or not isinstance(choices,tuple)
            or not 2<=len(choices)<=26 or not all(isinstance(x,str) and 1<=len(x)<=240 for x in choices)):
        return None
    q=" ".join(question.lower().replace("’","'").split()).rstrip(" .?:,")
    c=tuple(" ".join(x.lower().replace("’","'").split()).rstrip(" .") for x in choices)
    if not q or not all(c) or re.search(r"\b(?:not|untrue|incorrect|except|unless|least likely|false)\b",q):
        return None
    q=q.replace("per-cent","percent").replace("de-posits","deposits").replace("with- draws","withdraws")
    q=q.replace("con-stant","constant").replace("in-crease","increase").replace("discrimina-tion","discrimination")
    q=q.replace("addthree","add three")
    try:
        if "$" in q or re.search(r"\d",q):
            m=_scaled(q)
            if len(m)!=q.count("$") or any(x<=0 for x in m):
                return None
            if re.search(r"(?:-|−) *\$",q) and not ("profit" in q and r"\pi" in q):
                return None
            q=re.sub(rf"\b({_COUNT}) percent\b",lambda z:str(_num(z[1]))+"%",q)
            r=tuple(_num(x)/100 for x in _RATE.findall(q))
            if q.count("%")!=len(r):
                return None
            for model in (_bank,_consumption,_macro,_business,_account,_securities):
                hit=model(q,c,m,r)
                if hit:
                    return hit
            return None
        if not re.search(r"market|demand|supply|compet|econom|product|cost|fiscal|monetary|currency|"
                         r"deficit|interest|phillips|unemployment|monopoly|export|goods|federal|inflation",q):
            return None
        for model in (_market,_demand_shifts,_stabilize,_policy_axes,_firm,_definitions):
            hit=model(q,c)
            if hit:
                return hit
    except (ValueError,ZeroDivisionError,OverflowError):
        return None
    return None

# A single displacement, with both observable axes and a stated supply model.
# The result is an endpoint in sign space, not an absolute price or GDP.
_SHIFT_QUESTION = re.compile(
    r"(?:what (?:happens|will happen|would happen) to|how (?:will|would)) "
    r"(?:the )?equilibrium(?: (?:price(?: level)?|quantity(?: of output)?) and "
    r"(?:the )?(?:equilibrium )?(?:price(?: level)?|quantity(?: of output)?))?"
    r"(?: change)? (?P<condition>if (?:the )?aggregate (?P<curve>demand|supply) curve "
    r"shifts? to the (?P<direction>left|right))\? "
    r"assume (?:an? )?(?P<model>upward[- ]sloping|vertical|classical) aggregate supply curve\.?"
)


def equilibrium_transition(question, choices, proof):
    """Check the proposed price and output signs by clearing the market.

    Let p and q denote deviations from the initial equilibrium. A typical
    downward demand curve has q = d - a*p, a>0. Supply has q = s + b*p,
    b>0 (upward) or b=0 (vertical). With a single nonzero d or s the
    signs of p=(d-s)/(a+b), q=(b*d+a*s)/(a+b) are invariant to the
    positive slopes. Use unit magnitudes only to represent those signs.
    """
    if proof.rule != "markets_shocks":
        return None
    q = " ".join(question.casefold().split())
    m = _SHIFT_QUESTION.fullmatch(q)
    if not m or (q.count("price") != q.count("quantity")):
        return None
    vertical = m["model"] in ("classical", "vertical")
    if vertical and m["curve"] == "supply":
        return None
    shift = 1 if m["direction"] == "right" else -1
    d, s = (shift, 0) if m["curve"] == "demand" else (0, shift)
    b = 0 if vertical else 1
    price = F(d - s, 1 + b)
    output = d - price
    if output != s + b * price:
        return None
    signs = tuple((x > 0) - (x < 0) for x in (price, output))
    if str(signs) != proof.value:
        return None
    outcomes = []
    for raw in choices:
        alternative = " ".join(raw.lower().split()).rstrip(" .")
        effect = _outcome(alternative)
        if effect is None and re.fullmatch(
                r"(?:the )?(?:equilibrium )?price(?: level)? and (?:equilibrium )?quantity"
                r"(?: of output)? (?:both )?fluctuate unpredictably", alternative):
            effect = ("?", "?")
        if effect is None or any(x not in (-1, 0, 1, "?") for x in effect):
            return None
        outcomes.append(effect)
    if outcomes.count(signs) != 1 or outcomes.index(signs) != proof.index:
        return None
    return (m["condition"], m["model"], ("equilibrium", 0, 0),
            ("price-output-signs", *signs), "q=d-a*p=s+b*p; a>0, b=0 if vertical else b>0")
