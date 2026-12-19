# SPDX-License-Identifier: Apache-2.0
"""Molar quantities, dilute colligative effects, and ideal gas relations."""
import re
from math import isfinite, ceil, floor
from mmlu_atoms import _clean, _N
from mmlu_solution import _rounded

NA=6.02214076e23

def _pick(c,rule,trace,value,unit):
    if not isfinite(value) or value <= 0:return None
    hits=[]
    for i,s in enumerate(c):
        m=re.fullmatch(rf"({_N}){unit}",s)
        if m and _rounded(m[1],value):hits.append(i)
    if len(hits)==1:return hits[0],"molecular_"+rule,trace,format(value,".12g")

def infer(question,choices):
    q=_clean(question);c=tuple(_clean(s) for s in choices)
    try:return _infer(q,c)
    except (ValueError,ArithmeticError,TypeError):return None

def _infer(q,c):
    n=_N
    if m:=re.fullmatch(rf"({n}) g of [a-z]+ \([a-z0-9_]+, molecular weight=({n}) g/mole\) is added to ({n}) g of [a-z]+\. determine the molality of the resulting solution",q):
        mass,molar,solvent=map(float,m.groups())
        return _pick(c,"molality","molality = solute mass / molar mass / solvent kg",mass/molar/(solvent/1000),r" (?:molal|mol/kg)")
    if m:=re.fullmatch(rf"the time required for a volume of gas, ([a-z]), to effuse through a small hole was ({n}) sec\. the time required for the same volume of (oxygen|nitrogen|helium|hydrogen|neon|argon) was ({n}) sec\. calculate the molecular weight of gas \1",q):
        molar={"oxygen":32,"nitrogen":28,"helium":4,"hydrogen":2,"neon":20,"argon":39.95}[m[3]]
        return _pick(c,"effusion","equal volume Graham law: M_unknown=M_ref*(t_unknown/t_ref)^2",molar*(float(m[2])/float(m[4]))**2,r" *(?:amu|g/mol(?:e)?)?")
    if m:=re.fullmatch(rf"what is the mass of one molecule of [a-z][a-z -]* \([a-z0-9_]+, molecular mass=({n})\)",q):
        return _pick(c,"single_mass","one molecule mass = molar mass / Avogadro constant",float(m[1])/NA,r" g")
    if m:=re.fullmatch(rf"([a-z0-9-]+), [a-z ,]+, has a molecular weight of ({n}) g/mole and a density of (?:about )?({n}) g/cm\^3\. what is the volume occupied by one molecule of \1",q):
        return _pick(c,"single_volume","one molecule volume = molar mass / density / Avogadro constant",float(m[2])/float(m[3])/NA,r" cm\^3")
    if m:=re.fullmatch(rf"determine the molecular weight of a gas if ({n}) g of it occupies ({n}) liters at ({n}) torr hg and ({n})°c\. r=({n}) liter - atm/mole - °k",q):
        mass,v,p,t,r=map(float,m.groups())
        return _pick(c,"ideal_gas","ideal gas law M=mRT/PV; P converted torr to atm",mass*r*(t+273.15)/(p/760*v),r" *(?:g/mol(?:e)?)?")
    if m:=re.fullmatch(rf"if a membrane contains ({n})% by weight of lipids and ({n})% protein, calculate the molar ratio of lipids to proteins\. assume that the lipid molecules have an average molecular weight of ({n}) and the proteins an average molecular weight of ({n})",q):
        a,b,ma,mb=map(float,m.groups())
        if abs(a+b-100)<1e-9:
            return _pick(c,"mass_to_mole_ratio","molar ratio = (mass fraction 1/M1)/(mass fraction 2/M2)",(a/ma)/(b/mb),r"")
    if m:=re.fullmatch(rf"liquid ([a-z]+) normally freezes at ({n})°c\. when ({n}) mole(?:s)? of solute is dissolved in ({n}) g of \1, the freezing point of the solution is ({n})°c\. when ({n}) g of ([a-z]+) is dissolved in ({n}) g of \1, the freezing point is ({n})°c\. what is the molecular weight of \7",q):
        t,nref,mref,tref,mass,solvent,tf=map(float,(m[2],m[3],m[4],m[5],m[6],m[8],m[9]))
        if t>tref and t>tf:
            k=(t-tref)/(nref/(mref/1000))
            return _pick(c,"freezing","calibrate Kf from reference; M=Kf*solute mass/(solvent kg*deltaT)",k*mass/(solvent/1000*(t-tf)),r" *(?:g/mole?)?")
    if m:=re.fullmatch(rf"the normal boiling point of ([a-z]+) is ({n})°c\. when ({n}) mole(?:s)? of a solute is dissolved in ({n}) g of \1, the boiling point of the resulting solution is ({n})°c\. when ({n}) g of (?:elemental )?([a-z]+) is dissolved in ({n}) g of \1, the boiling point of the solution is ({n})°c\. what is the molecular weight of \7",q):
        t,nref,mref,tref,mass,solvent,tf=map(float,(m[2],m[3],m[4],m[5],m[6],m[8],m[9]))
        if tref>t and tf>t:
            k=(tref-t)/(nref/(mref/1000))
            return _pick(c,"boiling","calibrate Kb from reference; M=Kb*solute mass/(solvent kg*deltaT)",k*mass/(solvent/1000*(tf-t)),r" *(?:\(g/mole?\)|g/mole?)?")
    if m:=re.fullmatch(rf"a solution contains ({n}) mg per ml of ([a-z]+) and 1e(\d+) latex particles per ml\. when a given volume of this solution is dried on a grid and viewed under the electron microscope, a typical field contains ({n}) protein molecules and ({n}) latex particles\. calculate the molecular weight of \2",q):
        mass,power,pro,latex=map(float,(m[1],m[3],m[4],m[5]))
        if 0<=power<=30:
            return _pick(c,"particle_reference","mass concentration / molecular number concentration * Avogadro constant",mass/1000/(10**power*pro/latex)*NA,r" g/mole?")

    # Formula inferred from measured total molar mass and reported elemental mass fractions.
    # Element names refer to atomic species, independently of compound identity.
    if re.fullmatch(r"(?:(?:a gas of molecular weight [\d.]+ was found to contain )|(?:the molecular weight of [a-z]+, [a-z ]+, is [\d.]+ and it contains ))[\d.%a-z ,]+\. (?:what is the molecular formula of this com-?pound|using three significant figures for the atomic weights, calculate the molecular formula of [a-z]+)",q):
        mm=re.search(rf"molecular (?:weight|mass) (?:of [a-z ,]+ is )?({n})\b",q)
        if not mm:return None
        atomic={"c":12.011,"carbon":12.011,"h":1.008,"hydrogen":1.008,"n":14.007,"nitrogen":14.007,"o":15.999,"oxygen":15.999,"cl":35.45,"chlorine":35.45,"s":32.06,"sulfur":32.06,"f":18.998,"fluorine":18.998,"br":79.904,"bromine":79.904}
        aliases={"carbon":"c","hydrogen":"h","nitrogen":"n","oxygen":"o","chlorine":"cl","sulfur":"s","fluorine":"f","bromine":"br"}
        pairs=re.findall(rf"({n}) *% *({'|'.join(sorted(atomic,key=len,reverse=True))})\b",q)
        if len(pairs)<2 or abs(sum(float(x) for x,_ in pairs)-100)>.15:return None
        formula={}
        for percentage,elem in pairs:
            symbol=aliases.get(elem,elem)
            if symbol in formula:return None
            aw=atomic[elem]
            if "three significant figures" in q:aw=float(f"{aw:.3g}")
            def half_step(raw):
                return 0.5*10**(-len(raw.partition(".")[2]))
            mass=float(mm[1]);pct=float(percentage)
            dm=half_step(mm[1]);dp=half_step(percentage)
            lo=(mass-dm)*(pct-dp)/100/aw
            hi=(mass+dm)*(pct+dp)/100/aw
            if ceil(lo)!=floor(hi) or ceil(lo)<1:return None
            formula[symbol]=ceil(lo)
        hits=[]
        for i,s in enumerate(c):
            tokens=re.findall(r"([a-z]+)_?(\d+)",s)
            if not tokens or "".join(e+v for e,v in tokens)!=s.replace("_",""):continue
            if len(tokens)!=len({e for e,v in tokens}):continue
            if {e:int(v) for e,v in tokens}==formula:hits.append(i)
        if len(hits)==1:return hits[0],"molecular_formula","atom count = measured molar mass * elemental mass fraction / atomic mass",str(sorted(formula.items()))
