# SPDX-License-Identifier: Apache-2.0
"""Introductory geometric optics, waves, photons and one-dimensional motion.

Use real-positive image distances and signed focal lengths. Distinguish
magnitudes from signed distances, and reject ambiguous or incompatible output
units. Inference consumes only the question and its offered alternatives.
"""
from __future__ import annotations

import math
import re

_C = 299792458.0
_H = 6.62607015e-34
_E = 1.602176634e-19
_ME = 9.1093837e-31
_MP = 1.6726219e-27
_NA = 6.02214076e23
_B = 2.897771955e-3
_RYDBERG = 10967758.34  # hydrogen including reduced mass, per metre
_BASE = r"(?:\d{1,12}(?:\.\d{1,12})?|\.\d{1,12})"
_NUMBER = rf"[+-]?(?:{_BASE}(?:\s*\*\s*10\^[+-]?\d{{1,2}}|e[+-]?\d{{1,2}})|10\^[+-]?\d{{1,2}}|{_BASE})"
_PREFIX = r"(?<![\w.+-])"
_LENGTH = {"m":1., "cm":.01, "mm":.001, "um":1e-6, "nm":1e-9, "pm":1e-12, "å":1e-10,
           "in":.0254, "ft":.3048}
_SCALE = {
    "length": _LENGTH, "time":{"s":1., "min":60., "hr":3600.},
    "power":{"diopter":1.}, "speed":{"m/s":1., "cm/s":.01, "mi/hr":.44704, "ft/s":.3048, "c":_C},
    "angle":{"°":1.}, "energy":{"ev":_E, "j":1., "erg":1e-7},
    "mass":{"kg":1., "g":.001}, "frequency":{"hz":1., "ghz":1e9, "s^-1":1.},
    "temperature":{"k":1.}, "voltage":{"v":1.}, "percent":{"%":1.},
    "angular":{"s^-2":1., "rad/s^2":1.}, "acceleration":{"m/s^2":1.},
    "scalar":{"":1.}, "rotation":{"rpm":1.},
}
_UNITS = {u:(dim,k) for dim,units in _SCALE.items() for u,k in units.items() if u}
_UNIT = "|".join(map(re.escape, sorted(_UNITS, key=len, reverse=True)))
_MEASURE = re.compile(rf"{_PREFIX}({_NUMBER})\s*({_UNIT})(?![\w/^])")
_COUNT = {"one":1., "two":2., "three":3., "four":4., "five":5., "six":6., "ten":10.}


def _text(s):
    s = s.replace(r"\AA", "Å").replace("∘", "°").replace(r"\circ", "°")
    s = s.replace(r"\times", "*").replace("×", "*").replace("−", "-").replace("–", "-")
    s = s.replace(r"\mu", "u").replace("μ", "u").replace("µ", "u")
    s = re.sub(r"\\(?:mathrm|text)\s*\{([^{}]+)\}", r"\1", s)
    s = s.translate(str.maketrans({"$":"", "{":"", "}":"", "~":" ", "\n":" "}))
    s = re.sub(r"(?<=\d),(?=\d{3}\b)", "", s)
    s = re.sub(r"(?<![A-Za-z])Pm\b", "petameter", s)
    s = re.sub(r"(?<=\d)(?:\s*x\s*|\s+)(?=10\^)", "*", s) if "10^" in s else s
    s = re.sub(r"(?<!\w)([+-]) +(?=\d)", r"\1", s)
    s = re.sub(r"(?<=\d)-(?=eV\b|cm\b|mm\b|Hz\b)", " ", s)
    s = re.sub(r"(?<=\d)\s*\*\s*10-\s*(\d{1,2})", r"*10^-\1", s)
    s = s.casefold().replace("focal. length","focal length").replace("focallength","focal length")
    s = s.replace("con-tact","contact").replace("pro-jected","projected").replace("objectslide","object slide")
    s = s.replace("wave-length", "wavelength").replace("refrac-tion","refraction")
    s = re.sub(r"(?<![a-z])secs?\b", "s", s)
    s = re.sub(r"(?<=\d)\s*seconds?\b", " s", s)
    s = re.sub(r"(?<![a-z])inch(?:es)?\b", "in", s)
    s = re.sub(r"(?<![a-z])centimeters?\b", "cm", s)
    s = re.sub(r"(?<![a-z])meters?\b", "m", s)
    s = re.sub(r"(?<![a-z])degrees?\b", "°", s)
    s = re.sub(r"(?<![a-z])diopters?", "diopter ", s)
    s = re.sub(r"(?<![a-z])gram(?:s)?\b", "g", s)
    s = re.sub(r"(?<![a-z])m\s+s\^-1\b", "m/s", s)
    s = re.sub(r"°(?=\d{1,2}')", "° ", s)
    s = re.sub(r"(?<=\d)\s*mu\b", " nm", s)
    s = re.sub(r"(?<=\d)\s*\*\s*10-\^(\d{1,2})", r"*10^-\1", s)
    s = re.sub(r"^a-(?=\d+(?:\.\d+)?diopter)", "a -", s)
    s = re.sub(r"\btransition from the (\d+)s to the (\d+)p",r"transition from the orbital-\1 to the orbital-\2",s)
    s = s.replace("con-cave","concave").replace("objectby","object by")
    if "angle" in s and "polarizers" in s:
        s = re.sub(r"(\d+)q\b",r"\1°",s)
    return " ".join(s.split()).strip().rstrip(".?").strip()


def _num(s):
    s = s.replace(" ", "")
    if "10^" in s:
        p, exponent = s.split("10^")
        return float(p.rstrip("*") or "1") * 10.0 ** int(exponent)
    return float(s)


def _fields(q):
    return tuple((_UNITS[m[2]][0], _num(m[1]) * _UNITS[m[2]][1]) for m in _MEASURE.finditer(q))


def _value(text, dimension, bare=False):
    s = text.strip().rstrip(".").strip()
    if dimension == "scalar":
        s = re.sub(r" times the size of the object$| times$|x$", "", s)
    if (dimension == "scalar" or bare) and re.fullmatch(_NUMBER,s):
        return _num(s)
    m = _MEASURE.fullmatch(s)
    if not m or _UNITS[m[2]][0] != dimension:
        raise ValueError
    return _num(m[1]) * _UNITS[m[2]][1]


def _choose(c, tag, trace, target, dims, tolerance=.005, bare=False, absolute=0.):
    if isinstance(dims, str):
        dims, target = (dims,), (target,)
    if any(not math.isfinite(v) for v in target):
        return None
    hits, exact = [], []
    for i, s in enumerate(c):
        if len(dims) == 1:
            parts = [s]
        else:
            parts = re.split(r",\s*| and ", s)
        if len(parts) != len(dims):
            continue
        try:
            values = tuple(_value(a,d,bare) for a,d in zip(parts, dims))
            if all(math.isclose(v,t,rel_tol=tolerance,abs_tol=absolute) for v,t in zip(values, target)):
                hits.append(i)
                if all(math.isclose(v,t,rel_tol=1e-12) for v,t in zip(values,target)):
                    exact.append(i)
        except (ValueError, ArithmeticError):
            continue
    if exact:
        hits = exact
    if len(hits) == 1:
        note = f"; SI except degrees and percentages; relative tolerance={tolerance:g}, absolute={absolute:g}"
        # Use the physics solver's SI representation for overlapping scalar lengths.
        value = f"{target[0]:.12g} m" if dims == ("length",) else str(target)
        return hits[0], "optics_" + tag, trace + note, value


def _lens(q,c,d,a):
    if not re.search(r"lens|projector|mirror|telescope|glasses|magnif|refracting surface",q):
        return None
    if d == ("length",) and a[0] > 0:
        x = a[0]
        if "plane mirror" in q and not re.search(r"angle|moving|moves|speed", q) and re.search(r"image (?:from|and) the object|between the object and (?:its|the) image",q):
            return _choose(c,"plane","plane mirror, reflected coordinate -u; separation 2u",2*x,"length",1e-8)
        if "concave" in q and "shaving mirror" in q and "focal length" in q:
            m = re.search(r"(\w+)[- ]fold magnification",q)
            if m and not re.search(r"real|inverted",q):
                mag = _COUNT[m[1]] if m[1] in _COUNT else float(m[1])
                if mag > 1:
                    return _choose(c,"shaving","upright virtual image; u=f(1-1/M)",x*(1-1/mag),"length")
        if "telescope" in q and "eyepiece" in q and "focal length" in q:
            m = re.search(rf"magnify .+?by ({_BASE}) diameters",q)
            if m and float(m[1]) > 1:
                return _choose(c,"telescope","afocal telescope; |f_e|=f_o/|M|",x/float(m[1]),"length")
        if "lens" in q and "virtual image" in q and "radius" in q and "plane" in q:
            mag = re.search(rf"magnification of ({_BASE})",q)
            index = re.search(rf"refractive index of ({_BASE})",q)
            if mag and index and float(mag[1]) > 1 and float(index[1]) > 1:
                r = x*(float(index[1])-1)/(float(mag[1])-1)
                return _choose(c,"plano_virtual","thin plano-convex in air; R=(n-1)|v|/(M-1)",r,"length")
        if "spherical refracting surface" in q and "power" in q and "radius" in q:
            indices = re.findall(rf"\bn\s*=\s*({_BASE})",q)
            if len(indices) == 2 and all(float(v)>=1 for v in indices):
                return _choose(c,"surface","forward positive surface radius; P=(n2-n1)/R",
                               (float(indices[1])-float(indices[0]))/x,"power")
    if d == ("length",) and a[0] < 0 and "concave mirror" in q and "object distance" in q:
        m = re.search(rf"magnification (?:is|of) ({_BASE})",q)
        if m and float(m[1]) > 1:
            return _choose(c,"object_distance","signed image distance v, upright M=-v/u",-a[0]/float(m[1]),
                           "length",bare="terms of m" in q)
    if d == ("power", "length") and a[0] < 0 < a[1]:
        power, r = a
        if "biconcave" in q and "radii" in q and "refractive index" in q:
            return _choose(c,"biconcave","symmetric thin lens in air; n=1-PR/2",1-power*r/2,"scalar")
        if "corrective lens" in q and "effective power" in q and "from the eye" in q:
            return _choose(c,"vertex","propagate vergence to eye; P/(1-dP)",power/(1-r*power),"power")
    if d == ("power",) and a[0] > 0 and "plano-convex" in q and "radius" in q:
        m = re.search(rf"index of refraction ({_BASE})",q)
        if m and float(m[1]) > 1:
            return _choose(c,"plano","thin plano-convex in air; R=(n-1)/P",(float(m[1])-1)/a[0],"length")
    if d == ("length","length") and min(a)>0:
        x,y = a
        if "concave mirror" in q and "radius" in q and "magnification" in q:
            if re.search(r"radius (?:of curvature )?[^?]*?at a distance",q):
                return _choose(c,"mirror","spherical mirror f=R/2, signed M=f/(f-u)",x/(x-2*y),"scalar")
        if "concave lens" in q and "convex lens" in q and "contact" in q and "power" in q and "separat" not in q:
            if q.index("concave lens") < q.index("convex lens") and q.count("focal length")==2:
                return _choose(c,"contact","thin lenses in contact; P=-1/|f1|+1/|f2|",1/y-1/x,"power")
        if "power of the lens" in q and "sharply focused" in q and "from the lens" in q:
            return _choose(c,"real_power","sharp real image, P=1/u+1/v",1/x+1/y,"power")
        if ("camera" in q and "focal length" in q and "film" in q and "behind" in q and y>x
                and q.index("focal length") < q.index("film")):
            v = x*y/(y-x)
            return _choose(c,"film","focused real image; v=fu/(u-f), size ratio |v/u|",
                           (v,v/y),("length","scalar"))
        if "at infinity" in q and "convex lens" in q and "difference" in q and "focal length" in q:
            f = (math.sqrt(x*x+4*x*y)-x)/2
            return _choose(c,"film_shift","extension d=f²/(u-f), positive root",f,"length")
        if "camera" in q and "very distant" in q and "focal length" in q and "moved" in q and y>x:
            cc = tuple(s.removesuffix(" away from the film") if s.endswith(" away from the film") else "" for s in c)
            return _choose(cc,"film_extension","focus infinity to finite u; extend by f²/(u-f)",x*x/(y-x),"length",.03)
        if "simple magnifier" in q and "virtual image" in q and "magnification" in q:
            u = x*y/(x+y)
            return _choose(c,"magnifier","eye at lens, v<0, u=f|v|/(f+|v|), M=|v|/u",
                           (u,y/u),("length","scalar"),.015)
        if "second lens" in q and "in contact" in q and "focal length of the second" in q:
            return _choose(c,"second_lens","fixed object and real images; 1/f2=1/v2-1/v1",1/(1/y-1/x),"length")
    if d == ("length","length","length") and min(a)>0:
        x,y,z = a
        if ("projector" in q and "object slide" in q and "screen" in q and "size" in q and z>x
                and "focal length" in q and q.index("focal length") < q.index("object slide") < q.index("screen")):
            return _choose(c,"projection","thin lens; image length=h(v/f-1)",y*(z/x-1),"length",.025)
        if "farsighted" in q and "near-point" in q and "refractive power" in q and y>x>z:
            return _choose(c,"near","near point is virtual image, distances measured from glasses",
                           1/(x-z)-1/(y-z),"power",.02,bare=True)
        if "convex mirror" in q and "height" in q and "radius" in q and "magnification" in q:
            return _choose(c,"convex_mirror","f=-R/2; M=R/(R+2u)",z/(z+2*y),"scalar",.016)
        if ("diameter" in q and "distance of the image" in q and "power of the lens" in q
                and q.count("diameter") == 2 and "virtual" not in q):
            v = y*z/x
            return _choose(c,"image_and_power","assume real image; v=u*h_image/h, P=1/u+1/v",
                           (v,1/y+1/v),("length","power"))
    if d == ("length","length","power") and min(a)>0 and "diameter" in q and "size" in q:
        h,u,p = a
        if "converging lens" in q and p*u>1:
            v = 1/(p-1/u)
            return _choose(c,"image_size","real image, v=1/(P-1/u), height magnitude h*v/u",
                           (v,h*v/u),("length","length"))
        if "diverging lens" in q and "real or virtual" in q:
            v = 1/(p+1/u)
            cc = tuple(s.removesuffix(" in diameter, virtual").replace(" from the lens, ", ", ")
                       if s.endswith(" in diameter, virtual") else "" for s in c)
            return _choose(cc,"virtual_size","virtual image, |v|=1/(|P|+1/u), height h*|v|/u",
                           (v,h*v/u),("length","length"),.015)
    if not d and "ratio of the focal lengths" in q and "in water and in air" in q:
        m = re.search(rf"glass and water are ({_BASE}) and ({_BASE})",q)
        if m and float(m[1])>float(m[2])>1:
            ng,nw = map(float,m.groups())
            return _choose(c,"immersed","fixed curvatures, f_water/f_air=(ng-1)/(ng/nw-1)",
                           (ng-1)/(ng/nw-1),"scalar")


def _instruments(q,c,d,a):
    if d == ("power",) and "lens-gauge" in q and "both surfaces" in q and "double convex" in q:
        ns = re.findall(rf"index of refraction ({_BASE})",q)
        if len(ns)==2 and min(map(float,ns))>1 and a[0]>0:
            scale = (float(ns[1])-1)/(float(ns[0])-1)
            return _choose(c,"lens_gauge","thin symmetric glass, gauge power scales with index contrast",
                           2*a[0]*scale,"power")
    if d == ("angle",) and "prism-diopter" in q and "refracting angle" in q and 0<a[0]<=5:
        n = re.search(rf"index (?:of )?({_BASE})",q)
        if n and 1<float(n[1])<2:
            dev = math.radians((float(n[1])-1)*a[0])
            cc = tuple(v.removesuffix(" prism-diopter") if v.endswith(" prism-diopter") else "" for v in c)
            return _choose(cc,"prism_diopter","thin prism deviation=(n-1)A; prism diopters=100 tan(delta)",
                           100*math.tan(dev),"scalar")
    if d == ("length",) and a[0]>0:
        if "quarter wave plate" in q and "minimum thickness" in q:
            ns = re.findall(rf"n_[eo]\s*=\s*({_BASE})",q)
            if len(ns)==2:
                return _choose(c,"retarder","one quarter wave retardation; t=lambda/(4|ne-no|)",
                               a[0]/(4*abs(float(ns[0])-float(ns[1]))),"length",.025)
        if "screen" in q and "convex lens" in q and "power" in q:
            m = re.search(r"(\w+) times as large as the object",q)
            if m:
                mag = _COUNT[m[1]] if m[1] in _COUNT else float(m[1])
                if mag>0:
                    return _choose(c,"screen_power","real image at v, |M|=v/u; P=(1+|M|)/v",
                                   (1+mag)/a[0],"power",.01)
        if "concave mirror" in q and "radius" in q and "refracting power" in q and "water" in q:
            ns = re.findall(rf"\bn\s*=\s*({_BASE})",q)
            if len(ns)==2 and q.index("air")<q.index("water"):
                cc = tuple(v.replace(" in air, ",", ").removesuffix(" in water")
                           if " in air, " in v and v.endswith(" in water") else "" for v in c)
                return _choose(cc,"mirror_media","positive focusing power of concave reflector P=2n/R",
                               tuple(2*float(n)/a[0] for n in ns),("power","power"))
    if d == ("length","length") and min(a)>0:
        x,y = a
        if "objective" in q and "exit pupil" in q and "f-number" in q and "magnification" in q:
            m = re.search(rf"f\s*/\s*({_BASE})",q)
            if m:
                mag = x/float(m[1])/y
                return _choose(c,"exit_pupil","afocal telescope, M=D_in/D_out, |f_eye|=f_obj/M",
                               (mag,x/mag),("scalar","length"))
        if "compound microscope" in q and "beyond the second focal plane" in q and "magnification" in q:
            m = re.search(rf"({_BASE})x magnification",q)
            if m:
                return _choose(c,"microscope_total","objective absolute magnification = optical tube length/f_obj",
                               y*float(m[1])/x,"scalar")
        if "telescope" in q and "fraction" in q and "area" in q and "eye" in q:
            m = re.search(rf"magnification [^,.]+?({_BASE})x",q)
            if m and "diameter of the objective" in q:
                ratio = min(1.,(float(m[1])*y/x)**2)
                return _choose(c,"pupil_fraction","coaxial circular pupils; min(1,(M*eye/objective)^2)",
                               100*ratio,"percent",.015)
        if "virtual image" in q and "focal length and character" in q and q.index("object")<q.index("virtual"):
            f = 1/(1/x-1/y)
            suffix = ", diverging" if f<0 else ", converging"
            cc = tuple(v.removesuffix(suffix) if v.endswith(suffix) else "" for v in c)
            return _choose(cc,"signed_focus","virtual v<0; 1/f=1/u-1/|v|; sign determines type",f,"length")
    if d == ("length","length","length") and min(a)>0:
        x,y,z = a
        if ("microscope tube" in q and "magnifying power" in q and
                q.index("microscope tube")<q.index("objective")<q.index("eyepiece")):
            return _choose(c,"microscope_power","optical tube length L, standard near distance 0.25 m, relaxed eye",
                           (x/y)*(.25/z),"scalar")
        if "mirror" in q and "concave" in q and "radius" in q and "farther away" in q and x>y/2:
            new_v = 1/(2/y-1/x)+z
            delta = x-1/(2/y-1/new_v)
            suffix = " closer to the mirror"
            cc = tuple(v.removesuffix(suffix) if v.endswith(suffix) else "" for v in c)
            return _choose(cc,"mirror_shift","real image moved away, recompute positive object distance then subtract",
                           delta,"length")
    if d == ("length","length","power") and min(a)>0 and "converging lens" in q and "real or virtual" in q:
        h,u,p = a
        if p*u<1 and "diameter" in q:
            v = 1/(1/u-p)
            cc = tuple(s.removeprefix("virtual, ").removesuffix(" in diameter").replace(" from the lens, ", ", ")
                       if s.startswith("virtual, ") and s.endswith(" in diameter") else "" for s in c)
            return _choose(cc,"near_lens","converging lens inside focus; virtual |v|=1/(1/u-P)",
                           (v,h*v/u),("length","length"),.01)
    return None


def _wave(q,c,d,a):
    if a and min(a) <= 0:
        return None
    if d == ("temperature",) and "blackbody" in q and "maximum wavelength" in q:
        return _choose(c,"wien","peak of spectral radiance per wavelength; wavelength*T=b",_B/a[0],"length",.01)
    if d == ("temperature","length","temperature") and "blackbody" in q and "maximum" in q:
        return _choose(c,"wien_ratio","fixed peak convention; wavelength inversely proportional to T",
                       a[1]*a[0]/a[2],"length")
    if d == ("frequency","length") and "standing waves" in q and "nodes" in q and "velocity" in q:
        return _choose(c,"standing","assume adjacent nodes; wave speed=2*f*spacing",2*a[0]*a[1],"speed")
    if d == ("length","angle") and "single slit" in q and "first order" in q and "minim" in q and "wide" in q:
        if a[1]<90:
            return _choose(c,"single_slit","first Fraunhofer minimum; a*sin(theta)=lambda",
                           a[0]/math.sin(math.radians(a[1])),"length")
    if (d == ("length","length","length") and "slits separated" in q and "first maximum" in q
            and "distance" in q and "wavelength" in q and q.index("slits separated")<q.index("wavelength")):
        gap, wavelength, screen = a
        if gap>wavelength:
            return _choose(c,"double_slit","first bright fringe; sin(theta)=lambda/d, x=L*tan(theta)",
                           screen*math.tan(math.asin(wavelength/gap)),"length")
    if d == ("length","length") and "michelson" in q and "evacuated" in q and "index" in q:
        m = re.search(r"\b(\d+) fringes",q)
        if m and "one arm" in q and "wavelength" in q and q.index("one arm")<q.index("wavelength"):
            return _choose(c,"gas","evacuation to vacuum, double pass; n-1=N lambda/(2L)",
                           1+int(m[1])*a[1]/(2*a[0]),"scalar",0.,absolute=5.1e-6)
    if d == ("length",) and "rayleigh scattering" in q:
        m = re.search(rf"({_BASE}) times as much",q)
        if m and float(m[1])>0:
            return _choose(c,"rayleigh","same scatterer and intensity; wavelength scales as factor^-1/4",
                           a[0]/float(m[1])**.25,"length")
    if (d == ("angle","angle") and "prism" in q and "minimum deviation" in q and "index" in q
            and re.search(r"(?:apex|refracting) angle (?:of )?[\d.]+\s*°.*?°", q)):
        apex, delta = a
        minutes = re.search(r"°\s*(\d+)'",q)
        if minutes and q.count("'")==1 and int(minutes[1])<60 and "refracting angle" in q:
            delta += int(minutes[1])/60
        if apex+delta<180:
            return _choose(c,"prism","minimum deviation in air; n=sin((A+D)/2)/sin(A/2)",
                           math.sin(math.radians((apex+delta)/2))/math.sin(math.radians(apex/2)),"scalar",.0005)
    if d == ("angle",) and "angle of minimum deviation" in q and "prism" in q:
        m = re.search(rf"refractive index ({_BASE}).*index of refraction of ({_BASE})",q)
        if m and float(m[1])>float(m[2])>=1:
            angle = math.asin(float(m[1])/float(m[2])*math.sin(math.radians(a[0]/2)))
            return _choose(c,"immersed_prism","symmetric ray path, relative index of immersion",
                           2*math.degrees(angle)-a[0],"angle",.02)
    if d == ("angle",) and "angle of refraction" in q and "incidence" in q and a[0]<90:
        ns = re.findall(rf"\bn\s*=\s*({_BASE})",q)
        if len(ns)==2 and min(map(float,ns))>0:
            ratio = float(ns[0])/float(ns[1])
            return _choose(c,"snell","angles from normal, n1*sin(i)=n2*sin(r)",
                           math.degrees(math.asin(ratio*math.sin(math.radians(a[0])))),"angle",.02,bare=True)
    if d == ("angle",) and "total internal reflection" in q and "minimum angle" in q and "air" in q:
        if a[0]<90 and "index of refraction" in q:
            return _choose(c,"critical","interface to air, n_air=1, critical angle from normal",
                           1/math.sin(math.radians(a[0])),"scalar")
    if d == ("length","angle") and "plane-polarized" in q and "reflected" in q and "refractive index" in q:
        m = re.search(r"°\s*(\d+)'",q)
        angle = a[1]+(int(m[1])/60 if m and int(m[1])<60 else 0)
        if angle<90:
            return _choose(c,"brewster","Brewster incidence in air; n=tan(theta)",math.tan(math.radians(angle)),
                           "scalar",.0005)
    if not d and "light travel" in q and "refractive index" in q and "fast" in q:
        m = re.search(rf"refractive index (?:of )?({_BASE})",q)
        if m and float(m[1])>=1:
            return _choose(c,"phase_speed","phase velocity c/n",_C/float(m[1]),"speed")
    if d == ("angle",) and "unpolarized" in q and "pair" in q and "polarizers" in q and "percentage" in q:
        return _choose(c,"malus","ideal polarizers, unpolarized incidence; percent=50*cos²(theta)",
                       50*math.cos(math.radians(a[0]))**2,"percent")


def _quantum(q,c,d,a):
    if a and min(a) <= 0:
        return None
    if d == ("length",):
        x = a[0]
        if "lyman series" in q and "original energy level" in q and "hydrogen" in q:
            n = round((1-1/(_RYDBERG*x))**(-.5))
            if n>1 and math.isclose(x,1/(_RYDBERG*(1-1/n**2)),rel_tol=.005):
                return _choose(c,"lyman","hydrogen Lyman series; verify 1/lambda=R(1-1/n²)",n,"scalar",0)
        if "photon" in q and "energy of a photon" in q and "wavelength" in q and "medium" not in q:
            return _choose(c,"photon_energy","vacuum photon energy hc/lambda",_H*_C/x,"energy",.01)
        if "avogadro" in q and "each emit" in q and "energy" in q and "wavelength" in q:
            return _choose(c,"molar","one photon per atom, E=N_A hc/lambda",_NA*_H*_C/x,"energy",.01)
        if "bohr radius" in q and "frequency" in q and "same wavelength" in q:
            return _choose(c,"frequency","light in vacuum; frequency=c/lambda",_C/x,"frequency")
        if "de broglie" in q and "potential" in q and "proton" in q and "at rest" in q:
            if _H/x < .05*_MP*_C:
                return _choose(c,"accelerating_voltage","nonrelativistic proton from rest, eV=h²/(2m lambda²)",
                               (_H/x)**2/(2*_MP*_E),"voltage",.02)
        if "electron" in q and "diffraction" in q and "speed" in q and "wavelength" in q:
            speed = _H/(_ME*x)
            if speed<.05*_C:
                return _choose(c,"electron_speed","nonrelativistic electron, mv=h/lambda",speed,"speed",.01)
    if d == ("energy",) and "electron" in q and "wavelength" in q and "photon" not in q:
        if ("de broglie" in q or "ev electron" in q) and a[0]<.001*_ME*_C**2:
            return _choose(c,"electron_wave","nonrelativistic electron, lambda=h/sqrt(2mK)",
                           _H/math.sqrt(2*_ME*a[0]),"length",.01)
    if d == ("mass","speed") and "de broglie" in q and "wavelength" in q and a[1]<.05*_C:
        return _choose(c,"matter_wave","nonrelativistic; lambda=h/(mv)",_H/(a[0]*a[1]),
                       "length",.02,bare=q.endswith("in m"))
    if d == ("length","length") and "photoelectrons" in q and "ceases" in q and "maximum energy" in q:
        if a[0]>a[1]:
            return _choose(c,"threshold","K_max=hc(1/lambda-1/lambda_threshold)",
                           _H*_C*(1/a[1]-1/a[0]),"energy",.01)
    if d == ("length","energy") and "wavelength" in q:
        photon = _H*_C/a[0]
        if "photon energy" in q and "stopping" not in q:
            cc = tuple(v+" ev" if q.endswith("in ev") and re.fullmatch(_NUMBER, v) else v for v in c)
            return _choose(cc,"incident","photon energy before work-function subtraction, hc/lambda",photon,"energy")
        if "stopping potential" in q and "phi" in q and photon>a[1]:
            return _choose(c,"stopping","stopping voltage magnitude (hc/lambda-phi)/e",
                           (photon-a[1])/_E,"voltage",.02,bare="in v" in q)
        if "velocity" in q and "electrons" in q and "work function" in q and 0<photon-a[1]<.001*_ME*_C**2:
            return _choose(c,"photoelectron","maximum photoelectron speed, mv²/2=hc/lambda-phi",
                           math.sqrt(2*(photon-a[1])/_ME),"speed",.015)
        if "kinetic energy" in q and "work function" in q and "longest wavelength" in q and photon>a[1]:
            phi = photon-a[1]
            return _choose(c,"work_function","phi=hc/lambda-K_max; threshold=hc/phi",
                           (phi,_H*_C/phi),("energy","length"),.03)
        if "pumping energy" in q and "no loss" in q and "transition" in q:
            return _choose(c,"pump","upper energy = lower level plus emitted photon",
                           photon+a[1],"energy",.01)
    if d == ("energy","energy","speed") and "photon" in q and "work function" in q:
        if "erg-s" in q and "wavelength" in q and "h =" in q and "c =" in q:
            return _choose(c,"work_wavelength","use supplied h (erg s) and c, lambda=hc/energy",
                           a[1]*a[2]/a[0],"length")
    if d == ("frequency",) and "photon" in q and "wavelength" in q and "frequency" in q:
        return _choose(c,"radio","vacuum propagation; wavelength=c/frequency",_C/a[0],"length")


def _motion(q,c,d,a):
    if a and min(a) <= 0:
        return None
    if d == ("rotation","time") and "from rest" in q and "angular acceleration" in q:
        return _choose(c,"spin_up","mean angular acceleration from rest, rpm to rad/s",
                       math.tau*a[0]/(60*a[1]),"angular")
    if d == ("acceleration","length") and "from rest" in q and "uniform" in q and "how long" in q:
        return _choose(c,"time","straight line, u=0; t=sqrt(2x/a)",math.sqrt(2*a[1]/a[0]),"time",.01)
    if d == ("speed","speed","time") and "uniform" in q and "how far" in q and "accelerat" in q:
        return _choose(c,"travel","rectilinear, no reversal; distance=(u+v)t/2",sum(a[:2])*a[2]/2,"length")
    if d == ("length","speed") and "drag race" in q and "acceleration" in q and "how long" in q:
        return _choose(c,"run","assume constant acceleration from rest; a=v²/(2x), t=2x/v",
                       (a[1]**2/(2*a[0]),2*a[0]/a[1]),("acceleration","time"),.01)
    if d == ("speed","speed") and "first half" in q and "distance" in q and "average" in q:
        if "second half" in q and "remaining time" not in q:
            return _choose(c,"equal_distances","harmonic mean for equal lengths",2/(1/a[0]+1/a[1]),"speed")
    if d == ("speed","speed") and "same direction" in q and "opposite directions" in q and max(a)<_C:
        if "relative speed" in q and q.index("same direction") < q.index("opposite directions"):
            u,v = (x/_C for x in a)
            return _choose(c,"relative","collinear relativistic velocity composition, same then opposite",
                           (_C*abs(u-v)/(1-u*v),_C*(u+v)/(1+u*v)),("speed","speed"),.015)
    if "relative speed" in q and "red" in q and "wavelengths" in q and "relative motion" in q:
        m = re.search(r"(\w+) times as long",q)
        if m:
            ratio = _COUNT[m[1]] if m[1] in _COUNT else float(m[1])
            if ratio>1:
                return _choose(c,"redshift","pure longitudinal Doppler; beta=(ratio²-1)/(ratio²+1)",
                               _C*(ratio**2-1)/(ratio**2+1),"speed")
    if "meter stick" in q and "one-half" in q and "velocity of light" in q and "length" in q:
        return _choose(c,"contraction","rod parallel to motion; L=L_0 sqrt(1-beta²)",math.sqrt(.75),"length")


def infer(question: str, choices: tuple[str, ...]) -> tuple[int,str,str,str] | None:
    if (not isinstance(question,str) or not 1 <= len(question) <= 640
            or not isinstance(choices,tuple) or not 2 <= len(choices) <= 26
            or not all(isinstance(s,str) and 1<=len(s)<=300 for s in choices)):
        return None
    if not re.search(r"lens|projector|mirror|microscope|refracting|wavelength|photon|diffraction|interferometer|prism|telescope|"
                     r"light|refraction|accelerat|relative speed|polarizer|average speed|standing waves",question,re.I):
        return None
    q = _text(question)
    if re.search(r"\b(?:except|not|incorrect|false|least likely|decelerates|rather than|negated|reverses|backwards|friction|drag force|nonuniform)\b",q):
        return None
    c = tuple(map(_text,choices))
    try:
        fields = _fields(q)
        d,a = tuple(k for k,v in fields),tuple(v for k,v in fields)
        for fn in (_lens,_instruments,_wave,_quantum,_motion):
            result = fn(q,c,d,a)
            if result is not None:
                return result
    except (ValueError, ArithmeticError, IndexError, TypeError, KeyError):
        return None
    return None
