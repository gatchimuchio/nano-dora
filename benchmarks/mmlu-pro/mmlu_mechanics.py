"""Exact small equations, proportions and textbook measurements for MMLU-Pro.

Interpret each entire prompt, with independent-variable names and units
preserved. Candidate positions, question identity, and labels are unavailable.
Only a single supported response to the requested task is admissible.
"""
from __future__ import annotations

from fractions import Fraction
from math import gcd, isqrt
import re

_N = r"(?:[0-9]{1,10}(?:\.[0-9]{1,8})?|\.[0-9]{1,8})"
_U = r"[0-9]{1,9}"
_D = r"[1-9][0-9]{0,8}"
_COUNT = "zero one two three four five six seven eight nine ten eleven twelve".split()
_UNIT = {
    "hz": "hz", "ohms": "ohm", "ω": "ohm", "watts": "w", "watt": "w", "volts": "v",
    "joules": "j", "joule": "j", "liters": "l", "liter": "l", "litres": "l",
    "m/sec^2": "m/s^2", "μf": "µf", "amperes": "a", "m/sec": "m/s",
    "gal/sec": "gal/s", "gallons per second": "gal/s", "degrees": "°",
}
Result = tuple[int, str, str, str]


def _scalar(raw):
    text = raw.strip()
    if re.fullmatch(rf"-?{_N}", text):
        return Fraction(text)
    if m := re.fullmatch(rf"(-?)({_U}) and ({_U}) over ({_D})", text):
        if int(m[3]) >= int(m[4]):
            raise ValueError
        return (-1 if m[1] else 1) * (int(m[2]) + Fraction(int(m[3]), int(m[4])))
    if m := re.fullmatch(rf"(-?{_U})(?: over | */ *)({_D})", text):
        return Fraction(int(m[1]), int(m[2]))
    if m := re.fullmatch(rf"\\frac\{{(-?{_U})\}}\{{({_D})\}}", text):
        return Fraction(int(m[1]), int(m[2]))
    raise ValueError


def _one(flags, law, derivation, value):
    hits = [i for i, flag in enumerate(flags) if flag]
    if len(hits) == 1:
        return hits[0], "mechanics_" + law, derivation, str(value)


def _quantity(choices, law, derivation, result, unit, implicit=False):
    vals, units = [], set()
    for choice in choices:
        m = re.fullmatch(rf"(-?{_N}) *(.*)", choice)
        if not m or (not m[2] and not implicit):
            return None
        units.add(_UNIT.get(m[2], m[2]))
        vals.append(Fraction(m[1]))
    if units != {unit} and not (implicit and units == {""}):
        return None
    return _one([v == result for v in vals], law, derivation, f"{result} {unit}")


def _affine(raw, symbol):
    """A pair (slope, intercept) over rationals. No free text or evaluation."""
    text = raw.replace(" over ", "/").replace(" ", "")
    if re.fullmatch(rf"-?{_N}(?:/{_N})?", text):
        num, _, den = text.partition("/")
        return Fraction(0), Fraction(num) / Fraction(den or "1")
    m = re.fullmatch(
        rf"(-?)((?:{_N})(?:/{_N})?\*?)?{symbol}(?:/({_N}))?([+-]{_N})?", text)
    if not m:
        raise ValueError
    num, _, den = (m[2] or "1").rstrip("*").partition("/")
    slope = Fraction(num) / Fraction(den or "1") / Fraction(m[3] or "1")
    return -slope if m[1] else slope, Fraction(m[4] or "0")


def _equation(q, choices):
    if m := re.fullmatch(rf"what number multiplied by (-?{_N}) equals (-?{_N})", q):
        q = f"solve {m[1]}z = {m[2]}"
    if m := re.fullmatch(rf"what number makes the equation (-?{_N}) */ *\? *= *(-?{_N}) true", q):
        if not Fraction(m[1]) or not Fraction(m[2]):
            return None
        q = f"solve {m[2]}z = {m[1]}"
    if m := re.fullmatch(rf"evaluate (-?{_N}) *\(([a-z]) *([+-]) *({_N})\) for \2 *= *(-?{_N})", q):
        a, b, x = Fraction(m[1]), Fraction(m[3]+m[4]), Fraction(m[5])
        result = a * (x + b)
        return _one([_scalar(c) == result for c in choices], "substitution",
                    f"{m[2]}={x}, {a}*({x}+({b}))", result)
    prompt = re.fullmatch(
        r"(?:solve(?: the equation)?|what is the value of ([a-z]) in(?: the equation)?) "
        r"([^=]{1,72})=([^=]{1,72}?)(?:\. check your answer| using mental math)?", q)
    if not prompt:
        return None
    lhs, rhs = prompt[2].strip(), prompt[3].strip()
    symbols = set(re.findall(r"[a-z]", (lhs+" "+rhs).replace(" over ", "/")))
    if len(symbols) != 1:
        return None
    var = symbols.pop()
    if prompt[1] and prompt[1] != var:
        return None
    if re.search(r"\d\s+\d", lhs + " = " + rhs):
        return None
    if "^" in lhs and rhs == "0":
        # For a genuine quadratic two proposed roots must reproduce both
        # the sum and product of roots. A valid scalar may occur only once.
        m = re.fullmatch(rf"(-?)({_D})?{var}\^2([+-])({_D})?{var}([+-]{_U})", lhs.replace(" ", ""))
        if not m:
            return None
        a, b, c = int(m[1]+(m[2] or "1")), int(m[3]+(m[4] or "1")), int(m[5])
        total, product = Fraction(-b,a), Fraction(c,a)
        if total * total <= 4 * product:
            return None
        hits = []
        for choice in choices:
            x, y = map(_scalar, choice.split(","))
            hits.append(x+y == total and x*y == product)
        return _one(hits, "quadratic", f"{lhs}=0, Vieta", f"sum={total},product={product}")
    a, b = _affine(lhs, var)
    c, d = _affine(rhs, var)
    if a == c:
        return None
    value = (d-b)/(a-c)
    counts = []
    for choice in choices:
        if choice == "none of these":
            counts.append(False)
            continue
        x = _scalar(re.sub(rf"^{var} *= *", "", choice))
        counts.append(a*x + b == c*x + d)
    return _one(counts, "affine", f"{lhs}={rhs}, {var}=({d}-({b}))/({a}-({c}))", value)


def _ratio(q, choices):
    if m := re.fullmatch(rf"which ratio (can|cannot) form a proportion with ({_U}) over ({_D})", q):
        target = Fraction(int(m[2]), int(m[3]))
        values = [_scalar(t) for t in choices]
        flags = [(v == target) == (m[1] == "can") for v in values]
        op = "==" if m[1] == "can" else "!="
        if not any(flags):
            return None
        return _one(flags, "proportion", f"ratio{op}{target}", values[flags.index(True)])
    if m := re.fullmatch(rf"which ratios are equal to ({_U}) *: *({_D})", q):
        target = Fraction(int(m[1]), int(m[2]))
        flags = []
        for choice in choices:
            items = choice.split(";")
            if len(items) < 2:
                return None
            vals = [_scalar(z.replace(":", "/")) for z in items]
            flags.append(all(v == target for v in vals))
        return _one(flags, "ratio_sets", "all ratios equal", target)
    if m := re.fullmatch(rf"what is ({_U}) */ *({_D})", q):
        pair = divmod(int(m[1]),int(m[2]))
        pairs = []
        for choice in choices:
            if not re.fullmatch(rf"{_U} remainder {_U}", choice):
                return None
            pairs.append(tuple(map(int, choice.split(" remainder "))))
        return _one([x == pair for x in pairs], "division", f"divmod({m[1]},{m[2]})", pair)
    if m := re.fullmatch(rf"write ({_U}) over ({_D}) as a decimal", q):
        value = Fraction(int(m[1]), int(m[2]))
        vals = []
        for choice in choices:
            repeat = re.fullmatch(rf"({_U})\.({_U}) repeating", choice)
            if repeat:
                vals.append(int(repeat[1]) + Fraction(int(repeat[2]), 10**len(repeat[2])-1))
            else:
                vals.append(_scalar(choice))
        return _one([v == value for v in vals], "decimal", "repetend d/(10^length-1)", value)
    mixed = re.fullmatch(rf"write ({_U}) and ({_U}) over ({_D}) as an improper fraction( in simplest form)?", q)
    pure = re.fullmatch(rf"write ({_U}) over ({_D}) in simplest form", q)
    if m := mixed or pure:
        a,b = int(m[1]), int(m[2])
        if mixed:
            if not a or b >= int(m[3]):
                return None
            a,b = a*int(m[3])+b, int(m[3])
        result = Fraction(a,b)
        reduced = pure or mixed[4]
        flags = []
        for c in choices:
            raw = re.fullmatch(rf"({_U}) over ({_D})", c)
            if not raw:
                return None
            num,den = int(raw[1]),int(raw[2])
            flags.append(num*b == den*a and (not reduced or gcd(num,den)==1))
        return _one(flags, "fraction", f"{a}/{b}, reduce={bool(reduced)}", result)


def _power(q, choices):
    if q.count("$") not in (0, 2):
        return None
    if m := re.fullmatch(rf"evaluate \$?\\log_([2-9]) +({_D})\$?", q):
        base, arg = int(m[1]), int(m[2])
        hits = []
        for c in choices:
            x = _scalar(c)
            if abs(x.numerator)>256 or x.denominator>128:
                return None
            hits.append(x>=0 and base**abs(x.numerator)==arg**x.denominator)
        return _one(hits, "log", f"{base}^a={arg}^b for option a/b", f"log_{base}({arg})")
    if m := re.fullmatch(rf"write ({_D})(?: *[•×*] *\1){{1,63}} using exponents", q):
        count = len(re.split("[•×*]", q))
        flags = [bool(re.fullmatch(rf"{m[1]} *\^ *{count}", c)) for c in choices]
        return _one(flags, "exponent", f"equal factors={count}", f"{m[1]}^{count}")
    if m := re.fullmatch(r"write the prime factorization of ([1-9][0-9]{0,6})(?:\. use exponents where possible)?", q):
        n = int(m[1])
        def valid(raw):
            product, seen = 1, set()
            for term in re.split(" *[•×*] *",raw):
                z = re.fullmatch(r"([1-9][0-9]{0,6})(?:\^([1-9][0-9]?))?",term)
                if not z:
                    raise ValueError
                p = int(z[1])
                if p<2 or any(p%i==0 for i in range(2,isqrt(p)+1)):
                    return False
                if p in seen and "use exponents" in q:
                    return False
                seen.add(p)
                product *= p**int(z[2] or 1)
                if product>n:
                    return False
            return product==n
        return _one([valid(c) for c in choices], "factors", f"all bases prime, product={n}", n)


def _units(q, choices):
    if m := re.fullmatch(rf"what is the (complement|supplement) of an? ({_N})° angle", q):
        bound = 90 if m[1]=="complement" else 180
        x = Fraction(m[2])
        if x <= bound:
            return _quantity(choices, "angle", f"{bound}-{x}", bound-x, "°")
    if m := re.fullmatch(rf"a (?:net )?force of ({_N}) *(?:newtons?|n) *acts on a mass of ({_N}) (grams?|g|kilograms?|kg)\. what is the acceleration",q):
        f,mass = Fraction(m[1]),Fraction(m[2])/(1 if m[3].startswith("k") else 1000)
        return _quantity(choices,"acceleration",f"F_net={f}N,m={mass}kg,a=F_net/m",f/mass,"m/s^2")
    if m := re.fullmatch(rf"an electric heater takes ({_N}) (?:amperes|a) from a ({_N})[- ]volt line\. what is its power rating",q):
        amps,volts = map(Fraction,m.groups())
        return _quantity(choices,"power",f"resistive load, {amps}A * {volts}V",amps*volts,"w")
    if m := re.fullmatch(rf"when ({_N}) j are put into a device that puts out ({_N}) j of useful work, the efficiency of the device is",q):
        inp,out = map(Fraction,m.groups())
        if out<=inp:
            return _quantity(choices,"efficiency",f"{out}J/{inp}J*100",out/inp*100,"%")
    if m := re.fullmatch(rf"([a-z]+|{_D}) (capacitors|resistors) each of ({_N}) (µf|μf|ohms) are connected in (series|parallel), the equivalent (capacitance|resistance) of the system will be",q):
        n = int(m[1]) if m[1].isdigit() else _COUNT.index(m[1])
        cap = m[2]=="capacitors"
        if not n or cap != (m[6]=="capacitance") or cap != (m[4]!="ohms"):
            return None
        value = Fraction(m[3])
        if not value:
            return None
        scale = n if cap==(m[5]=="parallel") else Fraction(1,n)
        return _quantity(choices, "network", f"{n} ideal equal {m[2]} in {m[5]}, {value}*{scale}", value*scale,
                         "µf" if cap else "ohm")
    if m := re.fullmatch(rf"what is the volume in liters of a rectangular tank (?:which|that) measures *({_N}) (m|cm|mm) by ({_N}) (m|cm|mm) by ({_N}) (m|cm|mm)",q):
        a = [Fraction(m[i])/{"m":1,"cm":100,"mm":1000}[m[i+1]] for i in (1,3,5)]
        return _quantity(choices,"tank",f"dimensions in m={a}, L=m^3*1000",1000*a[0]*a[1]*a[2],"l")
    if m := re.fullmatch(rf"a water tank will hold ({_N}) gallons\. what flow rate, in gallons per second, is required to fill the tank in ({_N}) seconds",q):
        v,t = map(Fraction,m.groups())
        return _quantity(choices,"flow",f"empty tank, {v}gal/{t}s",v/t,"gal/s",True)
    if m := re.fullmatch(rf"an? (?:(?:north|south|east|west)bound )?(car|truck|bus|train|runner) travels a distance of ({_N}) m in ({_N}) s\. determine the (?:average )?speed of the \1",q):
        d,t = Fraction(m[2]),Fraction(m[3])
        return _quantity(choices,"speed",f"{d}m/{t}s",d/t,"m/s")
    if m := re.fullmatch(rf"write the unit rate for driving ({_N}) km in ({_N}) h(?:\. round to the nearest hundredth if necessary)?",q):
        d,t = map(Fraction,m.groups())
        v = d/t
        if "round" in q and (v*100).denominator!=1:
            return None
        return _quantity(choices,"speed",f"{d}km/{t}h",v,"km/h")


_MONEY = r"\$ *((?:[0-9]{1,3}(?:,[0-9]{3}){1,3}|[0-9]{1,10})(?:\.[0-9]{1,2})?)"
_ITEM = r"[a-z][a-z' -]{0,55}"
_BASE = r"(?:the |its )?(cost|selling price)"


def _money(s):
    return Fraction(s.replace(",", ""))


def _dollars(choices, law, expression, value):
    # Monetary amounts round once, at the end, to the nearest cent.
    if value < 0:
        return None
    cents = (value*200+1)//2
    vals = []
    for c in choices:
        m = re.fullmatch(_MONEY, c)
        if not m:
            return None
        vals.append(_money(m[1]))
    return _one([v*100 == cents for v in vals], law, expression + ", round half up to cents",
                "$"+f"{cents//100}.{cents%100:02d}")


def _percent(choices, law, expression, ratio):
    vals = []
    for c in choices:
        if m := re.fullmatch(rf"({_N}) *%", c):
            vals.append(Fraction(m[1]))
        elif m := re.fullmatch(rf"({_U})\(({_U})/({_D})\) *%", c):
            if int(m[2]) >= int(m[3]):
                return None
            vals.append(int(m[1])+Fraction(int(m[2]),int(m[3])))
        else:
            return None
    return _one([v == ratio*100 for v in vals], law, expression, f"{ratio*100}%")


def _commercial(q, choices):
    """List/net prices and markup. The denominator of each rate is explicit."""
    if re.search(r"\b(?:not|never|except|excluding|tax|plus|neither|without|twice|half)\b",q):
        return None
    if "discount" in q:
        net = r"what is the net (?:price|cost)"
        front = re.fullmatch(rf"{net} of (.+)", q)
        back = re.fullmatch(rf"(.+)\. {net}(?:, i\.e\., the market price)?", q)
        if m := front or back:
            body = m[1]
            descriptor = rf"{_ITEM} (?:list-priced at|priced at|list price (?:is|of))"
            discount = (r"(?: and on which the discount rate is | with a (?:trade )?discount of |"
                        r", less (?:series )?discounts? of |(?: and|\. it is(?: later)?)? discounted (?:first )?at )")
            terms = rf"({_N}%(?:(?:, |,? and (?:then )?(?:at )?){_N}%){{0,7}})"
            normal = re.fullmatch(rf"{descriptor} {_MONEY}{discount}{terms}", body)
            upfront = re.fullmatch(rf"an? {_MONEY} {_ITEM}{discount}{terms}", body)
            if not (m := normal or upfront):
                return None
            price = _money(m[1])
            rates = [Fraction(x)/100 for x in re.findall(_N,m[2])]
            if max(rates)>1:
                return None
            value = price
            for rate in rates:
                value *= 1-rate
            return _dollars(choices,"net_price",f"list={price}, successive net factors="+
                            "*".join(f"(1-{r})" for r in rates), value)
        if m := re.fullmatch(rf"how can you express the discount series ({_N}(?:-{_N}){{1,7}})% as (?:one|a) single discount",q):
            factor = Fraction(1)
            for x in m[1].split("-"):
                if Fraction(x)>100:
                    return None
                factor *= 1-Fraction(x)/100
            return _percent(choices,"discount_series",f"1-product(1-r) for {m[1]}%, net={factor}",1-factor)
        listed = rf"(?:if )?the list price of {_ITEM} is {_MONEY}"
        ask = r"what is the (?:percentage discount(?: offered)?|discount rate|amount of (?:trade )?discount)"
        pair = re.fullmatch(rf"{listed}(?: and the net price is |\. it sells(?: in {_ITEM})? at a net price of ){_MONEY}[,.] {ask}",q)
        pair = pair or re.fullmatch(rf"{_ITEM}, listed at {_MONEY}, is being sold at a discount, net price {_MONEY}\. {ask}",q)
        if pair:
            price, net_price = map(_money,pair.groups())
            if net_price>price:
                return None
            if "amount of" in q:
                return _dollars(choices,"discount",f"list-net={price}-{net_price}",price-net_price)
            return _percent(choices,"discount_rate",f"(list-net)/list=({price}-{net_price})/{price}",(price-net_price)/price)
    if "markup" in q:
        sale = rf"{_ITEM} sells for {_MONEY}\. "
        target = rf"find the percent markup based on {_BASE}"
        if m := re.fullmatch(rf"{sale}(?:it costs the retailer|the cost to the store is) {_MONEY}\. (?:{target}|find the dollar markup)", q):
            price, cost = _money(m[1]), _money(m[2])
            if price < cost:
                return None
            if not m[3]:
                return _dollars(choices,"markup",f"sale-cost={price}-{cost}",price-cost)
            base = price if m[3]=="selling price" else cost
            return _percent(choices,"markup_rate",f"(sale-cost)/{m[3]}=({price}-{cost})/{base}",(price-cost)/base)
        given = rf"(?:the markup is |there is a |it has a percent markup of )({_N})%(?: markup)? based on {_BASE}"
        if m := re.fullmatch(rf"{sale}{given}\. find the (cost|markup in dollars)(?: of the {_ITEM})?", q):
            price, rate = _money(m[1]), Fraction(m[2])/100
            cost = price*(1-rate) if m[3]=="selling price" else price/(1+rate)
            if cost<=0:
                return None
            return _dollars(choices,"markup_base",f"sale={price}, (sale-cost)/{m[3]}={rate}, solve {m[4]}",
                            cost if m[4]=="cost" else price-cost)
        if m := re.fullmatch(rf"(?:the markup on {_ITEM} is |{_ITEM} has a markup of )({_N})% based on {_BASE}\. {target}",q):
            rate = Fraction(m[1])/100
            base = 1-rate if m[2]=="selling price" else 1+rate
            if m[2]!=m[3] and base>0:
                return _percent(choices,"markup_conversion",f"{m[2]}=1, markup={rate}, {m[3]}={base}",rate/base)
    if "selling price" in q:
        left = rf"{_ITEM} sold {_ITEM} that cost (?:him|her|them) {_MONEY} for {_MONEY}"
        right = rf"the selling price of {_ITEM} which cost {_MONEY} is {_MONEY}"
        ask = r"(?:find the percent the selling price is|what percent is the selling price) of the cost"
        if m := re.fullmatch(rf"{left}\. {ask}",q) or re.fullmatch(rf"{right}\. {ask}",q):
            cost, sale = map(_money,m.groups())
            return _percent(choices,"relative_price",f"sale/cost={sale}/{cost}",sale/cost)
        if m := re.fullmatch(rf"find the (markup|cost) in dollars (?:on|of) {_MONEY} worth of stock at retail if the (cost|markup) is ({_N})% of (?:this |the )?selling price",q):
            price, rate = _money(m[2]), Fraction(m[4])/100
            if m[1]!=m[3] and rate<=1:
                return _dollars(choices,"retail",f"{m[1]}=sale-{m[3]}={price}*(1-{rate})",price*(1-rate))


def _scales(q,choices):
    if m := re.fullmatch(rf"what is the measure of an angle that turns through ({_U}/{_D}) of a complete circle",q):
        turns = _scalar(m[1])
        if turns<=1:
            return _quantity(choices,"turn",f"{turns}*360",turns*360,"°")
    if m := re.fullmatch(rf"a (?:certain )?map uses a scale of ({_N}) inch(?:es)? equals ({_N}) miles?\. how many miles are represented by ({_N}) inch(?:es)? on this map",q):
        ref,dist,length = map(Fraction,m.groups())
        return _quantity(choices,"scale",f"{dist} miles * {length} in/{ref} in",dist*length/ref,"miles",True)
    if m := re.fullmatch(rf"a (car|truck|bus) gets ({_N}) miles per gallon of gasoline(?: \(mi/gal\))?\. how many gallons of gasoline would the \1 need to travel ({_N}) miles",q):
        rate,dist = Fraction(m[2]), Fraction(m[3])
        return _quantity(choices,"fuel",f"{dist} miles / ({rate} miles/gal)",dist/rate,"gallons",True)
    if m := re.fullmatch(rf"each story of a building is ({_N}) (feet|meters) tall\. if the height of the building is ({_N}) \2, how many floors does the building have",q):
        h,total = Fraction(m[1]),Fraction(m[3])
        count = total/h
        if count.denominator==1 and count>0:
            return _quantity(choices,"floors",f"uniform stories, {total}/{h} in {m[2]}",count,"floors",True)


def infer(question: str, choices: tuple[str, ...]) -> Result | None:
    if (not isinstance(question,str) or not 1<=len(question)<=320 or not isinstance(choices,tuple)
            or not 2<=len(choices)<=26 or any(not isinstance(c,str) or not c.strip() or len(c)>100 for c in choices)):
        return None
    q = " ".join(question.lower().replace("−","-").split()).removesuffix("?").removesuffix(".")
    if not re.search(r"[0-9]", q):
        return None
    # Do not silently conflate different variables, prefixes, or unit
    # symbols via the English case folding used for the grammar.
    if "=" in q:
        symbols = {s for s in re.findall(r"(?<![A-Za-z])[A-Za-z](?![A-Za-z])", question)}
        if len({v.lower() for v in symbols}) != len(symbols):
            return None
        for choice in choices:
            if m := re.match(r"\s*([A-Za-z])\s*=", choice):
                if m[1] not in symbols:
                    return None
    if any(re.search(r"(?<![a-zA-Z])(?:M/(?:s|sec)|m/S|KM/H|[µμ]f)\b", t)
           for t in (question, *choices)):
        return None
    c = tuple(" ".join(s.lower().replace("−","-").split()) for s in choices)
    try:
        candidates = [x for f in (_equation,_ratio,_power,_units,_commercial,_scales) if (x:=f(q,c)) is not None]
    except (ValueError,ZeroDivisionError):
        return None
    return candidates[0] if len(candidates)==1 else None
