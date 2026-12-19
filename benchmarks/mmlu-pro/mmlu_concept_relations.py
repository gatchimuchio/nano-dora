# SPDX-License-Identifier: Apache-2.0
"""Definition-level relation algebra for standard scientific/statistical concepts.

Facts are independent of benchmark questions and candidate order. The relation
is evaluated from a typed predicate and its arguments; unsupported qualifiers
are not removed. Only a uniquely entailed option is proposed.
"""
from __future__ import annotations
import re

# A canonical relation is (subject, property, value).
# These are conventional definitions, not answers to stored questions.
FACTS={
    "nominal scale":{"ordered":"no","equal intervals":"no","true zero":"no"},
    "ordinal scale":{"ordered":"yes","equal intervals":"no","true zero":"no"},
    "interval scale":{"ordered":"yes","equal intervals":"yes","true zero":"no"},
    "ratio scale":{"ordered":"yes","equal intervals":"yes","true zero":"yes"},
    "alpha particle":{"charge":"positive","composition":"helium nucleus"},
    "beta minus particle":{"charge":"negative","composition":"electron"},
    "beta plus particle":{"charge":"positive","composition":"positron"},
    "gamma ray":{"charge":"neutral","composition":"photon"},
    "neutron":{"charge":"neutral","composition":"baryon"},
    "proton":{"charge":"positive","composition":"baryon"},
    "electron":{"charge":"negative","composition":"lepton"},
    "positron":{"charge":"positive","composition":"lepton"},
    "isothermal process":{"constant variable":"temperature"},
    "isobaric process":{"constant variable":"pressure"},
    "isochoric process":{"constant variable":"volume"},
    "adiabatic process":{"heat transfer":"zero"},
    "isentropic process":{"constant variable":"entropy"},
    "closed system":{"mass exchange":"no"},
    "isolated system":{"mass exchange":"no","energy exchange":"no"},
    "open system":{"mass exchange":"yes"},
    "elastic collision":{"kinetic energy conserved":"yes","momentum conserved":"yes"},
    "perfectly inelastic collision":{"kinetic energy conserved":"no","momentum conserved":"yes"},
    "ideal gas":{"internal energy depends on":"temperature"},
    "isotope":{"same":"proton number","different":"neutron number"},
    "isobar":{"same":"mass number","different":"proton number"},
    "isotone":{"same":"neutron number","different":"proton number"},
    "exothermic process":{"heat flow":"out of system","enthalpy change":"negative"},
    "endothermic process":{"heat flow":"into system","enthalpy change":"positive"},
    "oxidation":{"electron transfer":"loss","oxidation number change":"increase"},
    "reduction":{"electron transfer":"gain","oxidation number change":"decrease"},
    "anode":{"reaction":"oxidation"},
    "cathode":{"reaction":"reduction"},
    "primary succession":{"initial substrate":"no soil"},
    "secondary succession":{"initial substrate":"existing soil"},
    "mitosis":{"daughter cells":"two","chromosome number change":"unchanged"},
    "meiosis":{"daughter cells":"four","chromosome number change":"halved"},
    "transcription":{"template":"dna","product":"rna"},
    "translation":{"template":"mrna","product":"polypeptide"},
    "replication":{"template":"dna","product":"dna"},
    "type i error":{"null hypothesis truth":"true","decision":"reject"},
    "type ii error":{"null hypothesis truth":"false","decision":"fail to reject"},
}
ALIASES={
    "nominal":"nominal scale","ordinal":"ordinal scale","interval":"interval scale","ratio":"ratio scale",
    "isothermal":"isothermal process","isobaric":"isobaric process","isochoric":"isochoric process",
    "adiabatic":"adiabatic process","isentropic":"isentropic process",
    "alpha":"alpha particle","beta-":"beta minus particle","beta+":"beta plus particle",
    "gamma":"gamma ray","isotopes":"isotope","isobars":"isobar","isotones":"isotone",
}
PREDICATES={
    "has a true zero point":("true zero","yes"),
    "has an absolute zero":("true zero","yes"),
    "has equal intervals":("equal intervals","yes"),
    "is ordered":("ordered","yes"),
    "has no inherent order":("ordered","no"),
    "has no true zero":("true zero","no"),
    "occurs at constant temperature":("constant variable","temperature"),
    "occurs at constant pressure":("constant variable","pressure"),
    "occurs at constant volume":("constant variable","volume"),
    "occurs at constant entropy":("constant variable","entropy"),
    "involves no heat transfer":("heat transfer","zero"),
    "does not exchange mass with its surroundings":("mass exchange","no"),
    "does not exchange energy with its surroundings":("energy exchange","no"),
    "exchanges mass with its surroundings":("mass exchange","yes"),
    "involves loss of electrons":("electron transfer","loss"),
    "involves gain of electrons":("electron transfer","gain"),
    "involves an increase in oxidation number":("oxidation number change","increase"),
    "involves a decrease in oxidation number":("oxidation number change","decrease"),
    "has a positive charge":("charge","positive"),
    "has a negative charge":("charge","negative"),
    "has no electric charge":("charge","neutral"),
    "conserves kinetic energy":("kinetic energy conserved","yes"),
    "conserves momentum":("momentum conserved","yes"),
}
def _clean(s):
    return " ".join(s.casefold().replace("−","-").replace("’","'").split()).strip(" ?.:")

def _entity(s):
    s=_clean(s)
    for a in ("the ","an ","a "):
        if s.startswith(a):s=s[len(a):];break
    return ALIASES.get(s,s)

def infer(question,choices):
    q=_clean(question)
    c=tuple(_clean(x) for x in choices)
    if not 2<=len(c)<=26 or len(set(c))!=len(c) or len(q)>240:return
    # Query by property: bind the candidate concept first, then check the
    # complete predicate. Unknown candidate properties do not count as false.
    if m:=re.fullmatch(r"which (?:of the following )?(?:measurement scale|scale|process|particle|system|collision|type of process) ("+"|".join(map(re.escape,PREDICATES))+r")",q):
        prop,value=PREDICATES[m[1]]
        entities=[_entity(s) for s in c]
        if any(x not in FACTS or prop not in FACTS[x] for x in entities):return
        hits=[i for i,x in enumerate(entities) if FACTS[x][prop]==value]
        if len(hits)==1:return hits[0],"concept_relation",f"property={prop}; value={value}; checked={len(c)}",entities[hits[0]]
    # Query a value, requiring identical known dimension of every choice.
    if m:=re.fullmatch(r"(?:what (?:is|remains) (?:the )?|which (?:of the following )?(?:is|remains) )(?:constant variable|constant|unchanged) (?:in|during) (.+)",q):
        e=_entity(m[1]);prop="constant variable"
        if e not in FACTS or prop not in FACTS[e]:return
        value=FACTS[e][prop]
        allowed={"pressure","volume","temperature","entropy","enthalpy","internal energy","density","mass"}
        if not set(c)<=allowed:return
        hits=[i for i,v in enumerate(c) if v==value]
        if len(hits)==1:return hits[0],"concept_constant",f"{e}: {prop}",value
