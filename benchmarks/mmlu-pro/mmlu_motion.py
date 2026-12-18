# SPDX-License-Identifier: Apache-2.0
"""Elementary mechanics. Bind units and roles before applying any force law.

The quantity parser leaves dimension markers in place in the sentence.
Each law binds the order of those markers as well as the target variable.
Values are SI internally, including for cgs and customary-unit questions.
"""
from __future__ import annotations

import math
import re
from fractions import Fraction

from mmlu_algebra import _poly


_G = 6.67430e-11
_G0 = 9.8
_FOOT = .3048
_LBF = 4.4482216152605
_G_FT = 32 * _FOOT
_EARTH = 6.371e6
_UNITS = {
    "m/s^2": ("A", 1), "m/s2": ("A", 1), "n/kg": ("A", 1), "ft/s^2": ("A", _FOOT),
    "cm/s^2": ("A", .01), "m/s": ("V", 1), "ft/s": ("V", _FOOT), "cm/s": ("V", .01),
    "km/s": ("V", 1000), "km/h": ("V", 1 / 3.6), "mi/h": ("V", .44704), "mph": ("V", .44704),
    "kg": ("M", 1), "g": ("M", .001), "gm": ("M", .001), "slug": ("M", _LBF / _FOOT),
    "lb": ("F", _LBF), "n": ("F", 1), "nt": ("F", 1), "dyne": ("F", 1e-5),
    "km": ("L", 1000), "m": ("L", 1), "cm": ("L", .01), "ft": ("L", _FOOT),
    "mi": ("L", 1609.344), "yd": ("L", .9144),
    "s": ("T", 1), "min": ("T", 60), "h": ("T", 3600), "ns": ("T", 1e-9),
    "years": ("T", 31557600), "rev/min": ("W", math.pi / 30), "rad/s": ("W", 1),
    "rad/s^2": ("B", 1), "hz": ("H", 1), "s^-1": ("H", 1),
    "°": ("D", math.pi / 180), "rad": ("D", 1),
    "kg·m^2": ("I", 1), "lb·ft": ("Q", _LBF * _FOOT), "n·m": ("Q", 1),
    "n/m": ("K", 1), "dyne/cm": ("K", .001),
    "hp": ("P", 550 * _LBF * _FOOT), "w": ("P", 1), "j/s": ("P", 1),
    "j": ("E", 1), "kj": ("E", 1000), "mj": ("E", .001), "erg": ("E", 1e-7),
    "w-h": ("E", 3600), "": ("R", 1),
}
_ALIAS = {"seconds": "s", "second": "s", "sec": "s", "hours": "h", "hour": "h", "hr": "h",
          "minutes": "min", "minute": "min", "feet": "ft", "foot": "ft", "miles": "mi",
          "centimeters": "cm", "centimeter": "cm", "meters": "m", "meter": "m",
          "kilograms": "kg", "kilogram": "kg", "grams": "g", "gram": "g",
          "dynes": "dyne", "pounds": "lb", "pound": "lb", "lbs": "lb", "joules": "j",
          "newtons": "n", "slugs": "slug", "ergs": "erg", "revolutions": "rev",
          "degrees": "°", "horsepower": "hp"}
_WORD = re.compile(r"(?<![a-z])(" + "|".join(_ALIAS) + r")(?![a-z])")
_NUM = r"(?:\d{1,10}(?:\.\d{1,10})?|\.\d{1,10})(?:/\d{1,8})?"
_UNIT = "|".join(map(re.escape, sorted(filter(bool, _UNITS), key=len, reverse=True)))
_TOKEN = re.compile(rf"(?<![\w.^~])({_NUM})(?: *[×x*] *10\^(-?\d{{1,2}}))?[- ]?({_UNIT})(?![a-z0-9/^])")
_SCALE = {"half": .5, "twice": 2, "double": 2, "three times": 3, "four times": 4,
          "one-tenth": .1, "one-quarter": .25, "one-third": 1 / 3}
_FACTOR = "(" + "|".join(_SCALE) + ")"
# Ignore only short narrative spans containing no further given quantity or number.
_GAP = r"[^@\d?!]{0,112}?"


def _clean(text):
    # Preserve textbook lower-case 'nt' for newtons, never case-fold nanotesla.
    if re.search(r"(?<![A-Za-z])nT\b|MJ|mN|ms\^-1|\b(?:nm|mW|mHz|MN|MW)\b", text):
        raise ValueError
    s = text.lower().replace("$", "").replace("’", "'").replace("−", "-").replace("–", "-")
    s = re.sub(r"\\(?:m?athrm|mathbf)\{~?([^{}]*)\}", r"\1", s)
    s = re.sub(r"\^\{(-?\d+)\}", r"^\1", s).replace(r"^{\circ}", "°")
    s = s.replace(r"\times", "×").replace(r"\cdot", "·").replace("²", "^2")
    s = re.sub(r"(?<=\d),(?=\d{3}(?:\D|$))", "", s)
    s = s.replace("cen-timeters", "centimeters").replace("centi-meters", "centimeters")
    s = _WORD.sub(lambda m: _ALIAS[m[1]], s)
    s = re.sub(r"(?<=\d) *- *(?=\d)", "-", s)
    s = re.sub(r"\s*(?:/| per )\s*", "/", s)
    s = re.sub(r"(?<=\d)\s*-\s*(?=[a-z])", "-", s)
    s = s.replace(" squared", "^2").replace("rad · s^-1", "rad/s").replace("rad ·s^-1", "rad/s")
    # Plain 2 x 100 is multiplication. Never invent a missing exponent marker.
    return " ".join(s.split()).rstrip(" .?")


def _bind(s):
    values = []
    def token(m):
        dim, factor = _UNITS[m[3]]
        values.append(float(Fraction(m[1])) * (10.0 ** int(m[2] or 0)) * factor)
        return "@" + dim
    return _TOKEN.sub(token, s), tuple(values)


def _quantity(s, expected, implied=None, down_positive=False):
    if expected == "R" and re.fullmatch("-?" + _NUM, s):
        return float(Fraction(s))
    if implied and re.fullmatch("-?" + _NUM, s):
        return float(Fraction(s)) * implied
    sign = 1
    if s.startswith("-"):
        sign, s = -1, s[1:].strip()
    elif expected in {"V", "A"} and s.endswith(("downward", "upward")):
        sign = 1 if s.endswith("downward") == down_positive else -1
        s = re.sub(r",? *(?:downward|upward)$", "", s)
    bound, x = _bind(s)
    if bound == "@" + expected:
        return sign * x[0]
    raise ValueError


def _pick(c, tag, law, dim, value, tol=.006, *, implied=None, down_positive=False, split=r", | and "):
    targets = (value,) if len(dim) == 1 else value
    hits = []
    for i, s in enumerate(c):
        parts = [s] if len(dim) == 1 else re.split(split, s)
        if len(parts) != len(dim):
            continue
        try:
            actual = [_quantity(t, d, implied, down_positive) for t, d in zip(parts, dim)]
            if all(math.isclose(a, b, rel_tol=tol) for a, b in zip(actual, targets, strict=True)):
                hits.append(i)
        except (ValueError, ArithmeticError):
            pass
    if len(hits) == 1:
        return hits[0], "motion_" + tag, f"{law}; SI dimensions {dim}, rel tol {tol:g}", str(value)
    return None


def _roles(q, pattern):
    """Intervening prose cannot skip a quantitative input or a question."""
    if "|" not in pattern and re.findall("@[A-Z]", q) != re.findall("@[A-Z]", pattern):
        return None
    return re.fullmatch(pattern.replace("...", _GAP), q)


def _translation(q, x, c, g):
    if _roles(q, r"...starting from rest...acceleration of @A for @T\. what is its speed at the end of @T"):
        a, t, end = x
        if end == t:
            return _pick(c, "rest", f"constant a: {a}*{t}", "V", a * t)
    if _roles(q, r"...accelerates at a constant rate from @V to @V in @T...straight line\. "
                 r"what is the (?:average )?acceleration"):
        u, v, t = x
        return _pick(c, "acceleration", f"straight line: ({v}-{u})/{t}", "A", (v - u) / t)
    if _roles(q, r"...mass @M is at rest\. a net force of @F is applied for @T\. "
                 r"what is the final velocity\? how far...in the @T interval"):
        mass, f, t, end = x
        if t == end:
            v = f * t / mass
            return _pick(c, "impulse", f"from rest v={f}*{t}/{mass}, d=vt/2", "VL", (v, v * t / 2))
    if m := _roles(q, r"...positive x direction passes the origin at time t *= *0\. between t *= *0 and t *= *@T"
                      r"...constant speed of @V\. at t *= *@T...constant acceleration of @A in the "
                      r"(positive|negative) x direction\. the position x...at t *= *@T is"):
        start, u, switch, a, t = x
        if switch == start <= t:
            a *= 1 if m[1] == "positive" else -1
            return _pick(c, "piecewise", f"x={u}*{t}+{a}*({t}-{switch})²/2", "L", u * t + a * (t - switch)**2 / 2)
    if _roles(q, r"...straight road for @L at @V...over the next @T...another @L farther along..."
                 r"what is your overall displacement..."):
        a, _, _, b = x
        return _pick(c, "displacement", f"collinear, same direction: {a}+{b}", "L", a + b)
    if _roles(q, r"...speed of @V for @L, at a speed of @V for (?:the next )?@L, ...final @L at @V\. "
                 r"what was the average speed..."):
        u, a, v, b, d, w = x
        time = a / u + b / v + d / w
        return _pick(c, "average_speed", f"total path {a + b + d} / sum of leg times {time}", "V", (a + b + d) / time)
    if _roles(q, r"...covers a distance of @L in @T\. what is its speed in mi/h and in ft/s"):
        d, t = x
        pairs = [s if re.fullmatch(r"[-\d. ]+mi/h, [-\d. ]+ft/s", s) else "" for s in c]
        return _pick(pairs, "conversion", f"same speed {d}/{t} in mi/h and ft/s", "VV", (d / t, d / t))
    if _roles(q, r"...airspeed of @V in a @V crosswind \(at right angles\) has a groundspeed of"):
        u, v = x
        return _pick(c, "crosswind", f"perpendicular velocities: hypot({u},{v})", "V", math.hypot(u, v))
    if m := _roles(q, rf"...in an? (?:east|west|north|south)(?:ward|erly) direction\. "
                      rf"hiker ([12]) travels @L while hiker ([12]) travels ({_NUM}) times the distance "
                      rf"covered by hiker \1\. what is the displacement of hiker \2"):
        if m[1] != m[2]:
            return _pick(c, "scale", f"same direction {x[0]}*{m[3]}", "L", x[0] * float(Fraction(m[3])))
    return None


def _flight(q, x, c, g):
    # Unsupported gravitational or dissipative contexts invalidate Earth free flight.
    assumptions = re.sub(r"(?:neglect(?:ing)?|ignore|ignoring|no|without) (?:air resistance|drag)", "", q)
    if re.search(r"\b(?:moon|lunar|mars|martian|planet|venus|jupiter|drag|resistance|friction|buoyancy|"
                 r"terminal|wind|underwater|upward positive|downward positive)\b", assumptions):
        return None
    if "positive" in q and "released from rest" not in q:
        return None
    if m := _roles(q, r"...thrown vertically (upward|downward) with an initial speed of @V\. "
                      r"what is the velocity...@T later"):
        speed, t = x
        u = speed if m[1] == "upward" else -speed
        # Textbooks using g near 10 round the directed velocity coarsely.
        return _pick(c, "vertical", f"up positive, free flight: {u}-{g}*{t}", "V", u - g * t, .025)
    if m := _roles(q, r"(?:(?:take |taking )?(upward|downward) (?:as |is )?positive[,.] )?"
                      r"(?:a|an|the) [a-z-]+ is released from rest(?: at (?:a |some )(?:certain )?height)?"
                      r"(?: on earth)?\. what is its (speed|velocity) after falling @L"):
        up = m[1] == "upward" and m[2] == "velocity"
        speed = math.sqrt(2 * g * x[0])
        axis = "up" if up else "down"
        return _pick(c, "fall", f"{axis} positive, no drag: sqrt(2*{g}*{x[0]})", "V",
                     -speed if up else speed, down_positive=not up)
    if _roles(q, r"...thrown at an angle of @D to the ground\. if ...lands @L away, "
                 r"what was the initial speed..."):
        a, d = x
        if 0 < a < math.pi / 2:
            return _pick(c, "level_range", f"same level, no drag: sqrt({d}*{g}/sin(2*{a}))",
                         "V", math.sqrt(d * g / math.sin(2 * a)), .015)
    if _roles(q, r"...thrown horizontally...initial speed...@V and ...hits the ground @T later, "
                 r"from what height was it thrown\? \(neglect air resistance..."):
        _, t = x
        return _pick(c, "horizontal", f"zero vertical speed initially: {g}*{t}²/2", "L", g * t * t / 2)
    if m := _roles(q, r"...throw a ball...@L above the ground...moving at @V at an angle of @D "
                      r"(above|below) the horizontal\. how far horizontally...hit the ground\? "
                      r"ignore air resistance\. \(unit: m\)"):
        h, v, a = x
        if 0 <= a < math.pi / 2:
            vy = v * math.sin(a) * (1 if m[1] == "above" else -1)
            t = (vy + math.sqrt(vy * vy + 2 * g * h)) / g
            return _pick(c, "horizontal_range", f"positive root of {h}+{vy}t-{g}t²/2: t={t}",
                         "L", t * v * math.cos(a), .01, implied=1)
    if m := _roles(q, r"...released from rest and falls a distance ([a-z]) during the first s of time\. "
                 r"how far will it fall during the next s of time"):
        unit = m[1]
        ratios = [s.removesuffix(unit) if s.endswith(unit) else "" for s in c]
        return _pick(ratios, "second_interval", "from rest: displacement ratio (2²-1²)/1²", "R", 2**2 - 1)
    if _roles(q, r"...drop ...from rest...accelerates downward at @A\. if ...throw it downward "
                 r"assuming no air resistance its acceleration... is"):
        return _pick(c, "free_fall", f"initial velocity independent, downward g={x[0]}", "A", x[0], down_positive=True)
    return None


def _forces(q, x, c, g):
    if _roles(q, r"a force of @F produced an acceleration of @A\. what was the mass..."):
        f, a = x
        return _pick(c, "mass", f"single resultant: {f}/{a}", "M", f / a)
    if _roles(q, r"what is the resultant force on ...weighing @F when its acceleration is @A"):
        w, a = x
        return _pick(c, "resultant", f"mass from weight: ({w}/{g})*{a}", "F", w * a / g)
    if m := _roles(q, r"an elevator is accelerated (upward|downward) at @A\. if ...weighs @F, "
                      r"what is the tension in the supporting cable"):
        a, w = x
        y = a if m[1] == "upward" else -a
        if y >= - g:
            return _pick(c, "tension", f"up positive T={w}(1+{y}/{g})", "F", w * (1 + y / g))
    if _roles(q, r"a @M mass slides down an inclined plane @L long in @T, starting from rest\. "
                 r"what is the force acting on the @M"):
        m, d, t, check = x
        if m == check:
            return _pick(c, "slide", f"constant net force down slope {m}*2*{d}/{t}²", "F", 2 * m * d / t**2)
    if _roles(q, r"...engine working at the rate of @P...moving...at a rate of @V\. what force...exerting"):
        p, v = x
        return _pick(c, "power_force", f"parallel drive {p}/{v}", "F", p / v)
    if _roles(q, r"...constant horizontal force of @F...drag...at a constant speed of @V\. "
                 r"what power...expended\? how much work...in @T"):
        f, v, t = x
        return _pick(c, "work_power", f"parallel P={f}*{v}, W=P*{t}", "PE", (f * v, f * v * t))
    if _roles(q, r"...mass of @M is initially at rest\. if a force of @F is applied for (?:a period of )?@T, "
                 r"what kinetic energy is acquired..."):
        if re.search(r"\b(?:friction|resistance|rough|drag|damping|opposing|incline|gravity)\b", q):
            return None
        m, f, t = x
        return _pick(c, "impulse_energy", f"p={f}*{t}, K=p²/(2*{m})", "E", (f * t)**2 / (2 * m))
    if _roles(q, r"...work done on a @M ...hoisted @L in a time of @T is"):
        m, h, t = x
        if t > 0:
            return _pick(c, "hoist", f"steady lifting work {m}*{g}*{h}", "E", m * g * h, .021)
    if _roles(q, r"...lifts @M...to a height of @L...\(a\) how much work...perform\? "
                 r"\(b\) how much work...force of gravity"):
        m, h = x
        w = m * g * h
        return _pick(c, "lift_pair", f"slow lift W={m}*{g}*{h}, gravity -W", "EE", (w, -w))
    if _roles(q, r"lift a @F ...ideal pulley...downward with @F of force\. for every @L length...rises"):
        weight, pull, d = x
        return _pick(c, "pulley", f"ideal work balance {pull}*{d}/{weight}", "L", pull * d / weight)
    if _roles(q, r"a @M ...slides horizontally without friction at a speed of @V...constant force is applied..."
                 r"in the direction of its motion...travels @L with the constant force applied...removed..."
                 r"with a speed of @V\. ...magnitude of the applied force"):
        m, u, d, v = x
        if v >= u:
            return _pick(c, "kinetic", f"parallel work: {m}*({v}²-{u}²)/(2*{d})", "F", m * (v * v - u * u) / (2 * d))
    if _roles(q, r"...weighing @M starts from rest down a hill inclined at @D...@L down the hill...coasts for @L "
                 r"along level...until...stops\. find the coefficient of kinetic friction..."):
        if re.search(r"\b(?:frictionless|smooth|without friction|different|only|negligible|icy)\b", q):
            return None
        _, a, s, d = x
        if 0 < a < math.pi / 2:
            return _pick(c, "friction", f"uniform mu={s}sin({a})/({s}cos({a})+{d})", "R",
                         s * math.sin(a) / (s * math.cos(a) + d), .025)
    return None


def _collision(q, x, c):
    if _roles(q, r"...cart of mass @M moves horizontally...frictionless...speed of @V\. "
                r"when ...mass @M is dropped on the cart, what is the change in velocity..."):
        m, u, b = x
        return _pick(c, "capture", f"vertical drop stays aboard, conserved p_x: {m}*{u}/({m}+{b})-{u}",
                     "V", m * u / (m + b) - u)
    if _roles(q, r"a @M (\w+) strikes a @M \1 lying on a smooth horizontal surface squarely...speed of "
                r"the larger \1 is reduced from @V to @V\. what is the speed of the smaller \1..."):
        m, b, u, v = x
        if m > b and u > v:
            return _pick(c, "transfer", f"collinear, target at rest: {m}*({u}-{v})/{b}", "V", m * (u - v) / b)
    if m := _roles(q, rf"...ball of velocity @V strikes a smooth, heavy ...plate at an angle of @D from "
                     rf"the (normal|surface)\. if the coefficient of restitution is ({_NUM}) *, "
                     rf"at what (?:velocity|speed)...bounce off the plate"):
        v, a = x
        e = float(Fraction(m[2]))
        if 0 <= e <= 1 and 0 <= a <= math.pi / 2:
            a = a if m[1] == "normal" else math.pi / 2 - a
            return _pick(c, "bounce", f"smooth fixed plate: tangential unchanged, normal reversed times {e}",
                         "V", v * math.hypot(math.sin(a), e * math.cos(a)), .013)
    return None


def _rotation(q, x, c, g):
    if _roles(q, r"...rotates at @W and transmits @P...compute the torque..."):
        w, p=x
        return _pick(c, "torque", f"steady rotation P/omega={p}/{w}", "Q", p / w)
    if m := _roles(q, rf"...coefficient of static friction...turntable is ({_NUM})\. ...rotates at @W\. "
                     rf"what is the maximum distance from the center...will not slide"):
        mu=float(Fraction(m[1]))
        return _pick(c, "no_slip", f"level table: friction limit {mu}*{g}=r*{x[0]}²", "L", mu * g / x[0]**2)
    if _roles(q, r"...\(i *= *@I\)...angular speed of @W...rest...friction force of magnitude @F..."
                r"distance of @L from ...center\. how much time...come to rest"):
        inertia, w, f, r=x
        return _pick(c, "braking", f"tangential constant friction: {inertia}*{w}/({f}*{r})", "T", inertia * w / (f * r))
    if _roles(q, r"...radius @L initially at rest...angular acceleration of @B\. ...only rotates, "
                r"find the total distance...rim...in @T"):
        r, b, t=x
        return _pick(c, "arc", f"constant angular acceleration: {r}*{b}*{t}²/2", "L", r * b * t * t / 2)
    if _roles(q, r"...circle of radius @L...rotating at @W and the angular speed is (?:in|de)creasing "
                r"at @B\. ...find the magnitude \(unit: m/s\^2\) of the acceleration"):
        r, w, b=x
        return _pick(c, "components", f"radial={r * w * w}, tangential={r * b}", "A",
                     r * math.hypot(w * w, b), implied=1)
    if m:=_roles(q, r"...move in a circle with a @L radius...speed is @V and is (increasing|decreasing) "
                   r"at a rate of @A\. the angle between ...velocity and acceleration vectors is"):
        r, v, a=x
        if v > 0:
            y=a if m[1] == "increasing" else -a
            return _pick(c, "angle", f"atan2(radial={v * v / r},tangential={y})", "D", math.atan2(v * v / r, y))
    if _roles(q, r"...constant speed in a horizontal circle of radius @L, making a complete circle in @T\. "
                r"what is their acceleration\? \(unit: m/s\^2\)\)?"):
        r, t=x
        return _pick(c, "period", f"centripetal {r}*(2pi/{t})²", "A", r * (2 * math.pi / t)**2, .03, implied=1)
    if _roles(q, r"...speed is @V rounds a curve whose radius of curvature is @L\. what is its acceleration") or \
            _roles(q, r"...circular path...constant speed of @V\. ...radius of the circular track is @L, "
                     r"what...acceleration..."):
        if re.search(r"\b(?:tangent\w*|parallel|average|angular|component|longitudinal|along|changing)\b", q):
            return None
        v, r=x
        return _pick(c, "centripetal", f"constant speed: {v}²/{r}", "A", v * v / r)
    if _roles(q, r"what is the centripetal force...a @F ...around a curve of @L radius at a speed of @V"):
        weight, r, v=x
    elif _roles(q, r"a @F ...speed of @V rounds a curve whose radius is @L\. find ...centripetal force"):
        weight, v, r=x
    else:
        weight=None
    if weight is not None:
        return _pick(c, "radial_force", f"({weight}/{g})*{v}²/{r}", "F", weight / g * v * v / r)
    if _roles(q, r"...vertical circle...cord...minimum speed...top of ...cord barely taut..."
                r"\? assume radius of circle to be @L"):
        return _pick(c, "taut", f"zero tension at top: v²={g}*{x[0]}", "V", math.sqrt(g * x[0]))
    if m:=_roles(q, r"a (?:uniform )?(solid disk|solid cylinder|solid sphere|thin hoop) ...rolls down..."
                   r"without slipping\. ...what fraction of ...total kinetic energy is rotational kinetic energy"):
        k={"solid disk":.5, "solid cylinder":.5, "solid sphere":.4, "thin hoop":1}[m[1]]
        return _pick(c, "rolling", f"v=omega*r and k=I/(mr²)={k}; rotational share k/(1+k)", "R", k / (1 + k))
    if m:=_roles(q, rf"if the radius of the earth were to (decrease|increase) by ({_NUM}) percent "
                   rf"what would be the change in the length of the day\?...uniform sphere..."
                   rf"moment of inertia is i *= *2/5 *mr\^2"):
        factor=1 + float(Fraction(m[2])) * (.01 if m[1] == "increase" else -.01)
        if factor > 0:
            return _pick(c, "day", f"conserved angular momentum: |ΔT|=86400*|{factor}²-1|",
                         "T", 86400 * abs(factor * factor - 1), .01)
    return None


def _gravity(q, x, c):
    if _roles(q, r"...orbits @L above (?:the )?earth's surface; (?:the )?earth's radius is @L\. what is the "
                r"(?:acceleration due to earth's gravity|gravitational acceleration) experienced by..."):
        h, r=x
        return _pick(c, "altitude", f"spherical Earth: {_G0}*({r}/({r}+{h}))²", "A", _G0 * (r / (r + h))**2, .01)
    if m:=_roles(q, r"the radius of ([a-z]+) is (?:about )?" + _FACTOR + r" that of earth; the mass of \1 is "
                   r"(?:about )?" + _FACTOR + r" that of earth\. ...gravitational field at the surface of \1"):
        r, mass=_SCALE[m[2]], _SCALE[m[3]]
        return _pick(c, "surface", f"g * relative mass/radius²={_G0}*{mass}/{r}²", "A", _G0 * mass / r**2, .025)
    if m:=_roles(q, r"...planet whose mass and radius are each " + _FACTOR + r" that of earth\. "
                   r"if ...weighs @F on earth, how much...weigh on this planet"):
        k=_SCALE[m[1]]
        return _pick(c, "weight", f"W'={x[0]}*{k}/{k}²", "F", x[0] / k)
    if m:=_roles(q, r"...mass of @M and weight @F on earth\. what is the mass and weight..."
                   r"on a planet with " + _FACTOR + r" the gravity compared to earth"):
        mass, w=x
        pairs=[s.removeprefix("mass ").replace(" weight ", ", ") for s in c]
        return _pick(pairs, "weight_pair", f"mass unchanged; W scales by {_SCALE[m[1]]}",
                     "MF", (mass, w * _SCALE[m[1]]))
    if _roles(q, r"...perigee of @L and an apogee of @L above earth's surface\. how far...above earth..."
                r"rotated @D around earth from perigee"):
        hp, ha, theta=x
        if ha >= hp:
            p, a=hp + _EARTH, ha + _EARTH
            e=(a - p) / (a + p)
            h=p * (1 + e) / (1 + e * math.cos(theta)) - _EARTH
            return _pick(c, "ellipse", f"focus polar conic e={e}, perigee={p}, theta={theta}", "L", h, .013)
    if m:=_roles(q, r"...put a @M ...circular orbit @L above the earth's surface\. how much work...orbit\? "
                   r"...radius and mass are ...@L and ...@M\. \(unit: 10\^(-?\d{1,2}) j\)"):
        mass, h, r, earth=x
        return _pick(c, "orbital_work", f"rest at surface to circular: GMm(1/{r}-1/(2*{r + h}))",
                     "E", _G * earth * mass * (1 / r - .5 / (r + h)), implied=10.**int(m[1]))
    if m:=_roles(q, rf"...asteroid [a-z]+ has an orbital period of @T and an orbital eccentricity of "
                   rf"({_NUM})\. find the semi-major axis... \(unit: 10\^(-?\d{{1,2}}) m\)"):
        if 0 <= float(Fraction(m[1])) < 1:
            a=(1.3271244e20 * (x[0] / (2 * math.pi))**2)**(1 / 3)
            return _pick(c, "kepler", f"solar orbit: a³=GM_sun*({x[0]}/2pi)²", "L", a, implied=10.**int(m[2]))
    if _roles(q, r"...period of rotation of the earth...rotation speed increased...equator became weightless"):
        return _pick(c, "breakup", f"centripetal g at equator: T=2pi*sqrt({_EARTH}/{_G0})",
                     "T", 2 * math.pi * math.sqrt(_EARTH / _G0))
    if m:=_roles(q, r"what is the minimum escape (?:velocity|speed) of a spacecraft from the (moon|earth)"):
        mu, r={"earth":(3.986e14, _EARTH), "moon":(4.905e12, 1.7374e6)}[m[1]]
        return _pick(c, "escape", f"surface escape: sqrt(2*{mu}/{r})", "V", math.sqrt(2 * mu / r))
    if _roles(q, r"...placed in orbit @L above earth in a circular orbit\. calculate the minimum escape speed from earth"):
        r=_EARTH + x[0]
        return _pick(c, "escape_altitude", f"speed, not delta-v: sqrt(2GM_earth/{r})", "V", math.sqrt(2 * 3.986e14 / r))
    if _roles(q, r"with what force does the earth attract the moon"):
        return _pick(c, "mutual", "mean Earth-Moon distance: G*5.972e24*7.348e22/(3.844e8)²",
                     "F", _G * 5.972e24 * 7.348e22 / (3.844e8)**2, .011)
    if _roles(q, r"...gravitational attraction between ...spheres...m *= *@M, *m' *= *@M, *r *= *@L"):
        a, b, r=x
        return _pick(c, "spheres", f"center separation {r}: G*{a}*{b}/r²", "F", _G * a * b / r**2)
    if m:=_roles(q, r"...mass of ...@M, ...mass of ...@M, and ...(?:center-to-center distance|mean distance)"
                   r"...@L\. ...gravitational force...is x *\* *10\^(-?\d{1,2}) n[.,] what is x"):
        a, b, r=x
        return _pick(c, "newton", f"G*{a}*{b}/{r}² in units of 10^{m[1]} N", "F", _G * a * b / r**2,
                     .004, implied=10.**int(m[1]))
    if _roles(q, r"\(1\)...masses are @M and @M...centers @L apart\. with what force...attract each other\? "
                r"\(2\) at the surface of the earth g *= *@A\. ...sphere of radius @L, compute the mass of the earth"):
        a, b, r, g, radius=x
        return _pick(c, "gravitation", f"F=G*{a}*{b}/{r}², M={g}*{radius}²/G", "FM",
                     (_G * a * b / r**2, g * radius**2 / _G))
    return None


def _springs(q, x, c):
    if _roles(q, r"...mass of @M...spring...force of @F...length @L greater than its natural length\. "
                r"what is the period...simple harmonic motion..."):
        m, f, d=x
        return _pick(c, "period", f"Hooke law k={f}/{d}, T=2pi*sqrt(m/k)", "T", 2 * math.pi * math.sqrt(m * d / f))
    if _roles(q, r"...spring...proportional to the displacement...force of @F causes a displacement of @L..."
                r"@M ...@L...frictionless...release it from rest\. find the period...oscillation\. \(unit: s\)"):
        f, d, m, _=x
        return _pick(c, "oscillation", f"linear spring k={f}/{d} N/m; mass={m}", "T",
                     2 * math.pi * math.sqrt(m * d / f), .015, implied=1)
    if _roles(q, r"...mass @M ...when a @F ...sinks @L...person aboard...shm...single spring...find the "
                r"frequency of the oscillation\. \(unit: hz\)"):
        m, w, d=x
        return _pick(c, "loaded", f"static deflection: k={w}/{d}, loaded mass={m}+{w}/{_G0}", "H",
                     math.sqrt(w / d / (m + w / _G0)) / (2 * math.pi), .04, implied=1)
    if _roles(q, r"...block of mass @M along a (?:slick|frictionless)...initial speed is @V...spring "
                r"constant @K, what is the maximum compression..."):
        if re.search(r"\b(?:incline\w*|slope\w*|vertical\w*|rough|friction|drag|uphill|downhill)\b", q):
            return None
        m, v, k=x
        return _pick(c, "compression", f"neglect friction: mv²=kx², x={v}*sqrt({m}/{k})", "L", v * math.sqrt(m / k))
    if _roles(q, r"...horizontal, massless spring...mass of @M...displaced @L...speed of @V as it passes "
                r"through its equilibrium position\. in the absence of friction, what is the total mechanical energy..."):
        m, _, v=x
        return _pick(c, "spring_energy", f"kinetic at equilibrium {m}*{v}²/2", "E", m * v * v / 2)
    if _roles(q, r"two masses m_1 *= *@M and m_2 *= *@M...horizontal frictionless...connected by a spring..."
                r"force constant is k *= *@K\. find the frequency of oscillatory motion..."):
        m, n, k=x
        omega=math.sqrt(k * (1 / m + 1 / n))
        answers=[_pick(c, "relative", f"reduced mass: omega²={k}(1/{m}+1/{n})", "W", omega),
                 _pick(c, "relative_hz", f"omega={omega}; f=omega/2pi", "H", omega / (2 * math.pi))]
        if re.search(r"\b(?:hz|hertz)\b", q):
            return answers[1]
        if "rad/s" in q:
            return answers[0]
        hits=[r for r in answers if r]
        if len(hits) == 1:
            return hits[0]
    return None


def _kinematics(q, x, c):
    if m:=_roles(q, r"...position...equations? x *= *([ t\d.+*^-]+), where x is in m and t is in s\. "
                   r"what is the (acceleration|velocity)...at t *= *@T"):
        p=_poly(m[1])
        order=2 if m[2] == "acceleration" else 1
        if all(set(k) <= {"t"} for k in p):
            y=sum(float(v) * math.perm(len(k), order) * x[0]**(len(k) - order)
                  for k, v in p.items() if len(k) >= order)
            return _pick(c, "derivative", f"position polynomial, order {order} at t={x[0]}",
                         "A" if order == 2 else "V", y)
    if m:=_roles(q, rf"...thrown into the air with a velocity of @V, its height \(?in (ft|m)\)?..."
                   rf"given by y *= *([ t\d.+*^-]+)\. find the (?:velocity when t *= *({_NUM})|"
                   rf"average velocity...beginning when t *= *({_NUM}) and lasting @T)"):
        factor=_UNITS[m[1]][1]
        p=_poly(m[2])
        if set(p) - {"", "t", "tt"} or not math.isclose(float(p.get("t", 0)) * factor, x[0]):
            return None
        t=float(Fraction(m[3] or m[4]))
        if m[4]:
            if x[1] <= 0:
                return None
            t+=x[1] / 2
        y=(float(p.get("t", 0)) + 2 * t * float(p.get("tt", 0))) * factor
        return _pick(c, "quadratic", f"velocity at instant or interval midpoint t={t}; quadratic height", "V", y)
    return None


def infer(question: str, choices: tuple[str, ...]) -> tuple[int, str, str, str] | None:
    if len(question) > 640 or not 2 <= len(choices) <= 26 or any(len(s) > 300 for s in choices):
        return None
    if not re.search(r"speed|weigh|inertia|mass|tension|energy|force|torque|velocit|distance|spring|gravita|"
                     r"accelerat|orbit|rotat|displacement|throw|released|hoisted|pulley|pendulum", question, re.I):
        return None
    if re.search(r"\b(?:nonuniform|variable|uneven|not(?! slide)|except|never|false|gun|weapon|missile|rifle|bullet|projectile|"
                 r"bomb|rocket|collider|hazard|nuclear|biological|patient|explosive|medical|crypt\w*)\b|@", question, re.I):
        return None
    try:
        s=_clean(question)
        s=re.sub(r"[.?] return (?:the |a )?numeric value$", "", s)
        # Separate powers in a requested unit scale from physical givens.
        q, x=_bind(s.replace("x * 10^-", "x * 10^~"))
        q=q.replace("10^~", "10^-")
        c=tuple(map(_clean, choices))
        g=_G_FT if re.search(r"\d *(?:lb|ft|mi/h|mph)\b", s) else _G0
        for law in (_translation, _flight, _forces, _rotation):
            if result:=law(q, x, c, g):
                return result
        for law in (_gravity, _collision, _springs, _kinematics):
            if result:=law(q, x, c):
                return result
    except (ArithmeticError, ValueError, KeyError, IndexError, TypeError):
        return None
    return None
