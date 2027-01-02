# SPDX-License-Identifier: Apache-2.0
"""R46 independently authored, domain-separated positive knowledge declarations."""
from functools import lru_cache
from importlib import import_module
from urllib.parse import urlparse
from mmlu_r44k_relationships import Concept, ROLES, key, norm, tokens, catalog as r44_catalog
from mmlu_r45k_catalog import parse_new as r45_catalog, SOURCES as R45_SOURCES

MODULES={
 "biology":"biology","business":"business","chemistry":"chemistry",
 "computer science":"computer","economics":"economics","engineering":"engineering",
 "health":"health","history":"history","law":"law","mathematics":"mathematics",
 "other":"other","philosophy":"philosophy","physics":"physics","psychology":"psychology",
}
ROWS={d:import_module("mmlu_r46k_"+m).ROWS for d,m in MODULES.items()}
SOURCES=dict(R45_SOURCES)
# Broad audit destinations, not claims of individualized source retrieval.
PARENTS={
 "membrane enzyme":"enzyme", "carbon fixation enzyme":"enzyme",
 "nucleic acid enzyme":"enzyme","energy metabolism pathway":"metabolic pathway",
 "fermentation pathway":"metabolic pathway","carbon fixation pathway":"metabolic pathway",
 "carbon fixation strategy":"photosynthetic concept","photosynthetic pigment":"biological pigment",
 "chloroplast region":"chloroplast structure","RNA processing mechanism":"gene expression process",
 "DNA replication mechanism":"nucleic acid process","chromatin structural unit":"chromatin structure",
 "gene sequence region":"gene structure","gene regulatory region":"gene structure",
 "coding sequence variation":"sequence variation","replication intermediate":"nucleic acid structure",
 "chromosome segregation error":"chromosome variation mechanism","chromosome number variation":"genetic variation",
 "biogeochemical process":"ecosystem process","aquatic ecosystem process":"ecosystem process",
 "landscape ecology process":"ecosystem process",
 "accounting identity":"accounting concept","accounting report":"accounting representation",
 "depreciation method":"accounting allocation method","inventory cost allocation":"accounting allocation method",
 "inventory accounting system":"accounting system","income statement expense":"accounting item",
 "financial statement representation":"financial representation","cash flow classification":"accounting classification",
 "working capital ratio":"financial ratio","bond valuation measure":"financial measure",
 "bond risk measure":"investment risk measure","investment decision measure":"financial measure",
 "inventory control parameter":"inventory management concept","production planning method":"operations management method",
 "project scheduling method":"operations management method","quality management representation":"quality management tool",
 "quality management method":"operations management method","growth strategy":"corporate strategy",
 "economic inquiry type":"economic methodology","economic behavior model":"economic model",
 "oligopoly model":"market economic model","macroeconomic model":"economic model",
 "economic growth model":"economic model","demand function":"consumer choice concept",
 "market concentration measure":"economic measure","poverty measure":"economic measure",
 "inequality measure":"economic measure","foreign exchange measure":"economic measure",
 "production quantity":"production concept","consumer theory identity":"consumer choice concept",
 "externality type":"externality","exchange rate regime":"economic policy regime",
 "economic growth process":"economic development concept","monetary model quantity":"monetary quantity",
 "ancient legal inscription":"historical document","medieval constitutional document":"historical document",
 "medieval administrative survey":"historical document","late Roman administrative document":"historical document",
 "Byzantine legal compilation":"historical document","Christian monastic text":"historical document",
 "Hellenistic polity":"historical polity","ancient Mediterranean polity":"historical polity",
 "medieval Iberian polity":"historical polity","Mongol successor polity":"historical imperial polity",
 "medieval Islamic polity":"historical polity","historical South Asian polity":"historical polity",
 "historical Southeast Asian polity":"historical polity","Andean historical polity":"historical polity",
 "North American Indigenous polity":"historical polity","Mesoamerican historical polity":"historical polity",
 "Egyptian historical period":"historical period","Japanese historical period":"historical period",
 "Mesopotamian historical period":"historical period","Roman historical period":"historical period",
 "Japanese military government":"historical government","Roman governance arrangement":"historical government",
 "US federal jurisdiction category":"US procedural concept","civil procedure pleading":"civil procedure document type",
 "civil procedure motion":"procedural legal concept","civil procedure mechanism":"procedural legal concept",
 "civil procedure claim":"procedural legal concept","discovery device":"procedural legal concept",
 "judicial order type":"procedural legal concept","appellate disposition":"judicial disposition",
 "appellate review standard":"legal review standard","constitutional review standard":"legal review standard",
 "impeachment evidence":"evidence type","evidentiary privilege":"evidentiary doctrine",
 "US constitutional clause":"constitutional legal concept","interpretive canon":"legal interpretation concept",
 "cardiac valve":"cardiac structure","cardiac muscle structure":"cardiac structure",
 "cardiac conduction structure":"cardiac structure","cardiac mechanics concept":"cardiovascular physiological concept",
 "cardiovascular physiological measure":"physiological measure","respiratory physiological measure":"physiological measure",
 "renal physiological measure":"physiological measure","blood vessel category":"vascular structure",
 "renal vascular structure":"vascular structure","immune physiological process":"immune mechanism",
 "bone marrow cell type":"cell type",
 "thyroid hormone":"endocrine hormone","steroid hormone":"endocrine hormone",
 "peptide hormone":"endocrine hormone","pituitary hormone":"endocrine hormone",
 "gas exchange process":"respiratory physiological process","renal transport process":"renal physiological process",
 "renal concentration mechanism":"renal physiological process","renal signaling enzyme":"enzyme",
 "sleep neural activity":"neural physiological phenomenon","sleep stage":"sleep physiology concept",
 "biological rhythm":"physiological process","memory distortion phenomenon":"memory phenomenon",
 "memory retrieval phenomenon":"memory phenomenon","memory theory":"psychological theory",
 "perceptual phenomenon":"psychological phenomenon","depth perception cue":"perceptual cue",
 "auditory localization cue":"perceptual cue","color perception theory":"perception theory",
 "auditory perception theory":"perception theory","cognitive interference phenomenon":"cognition phenomenon",
 "executive function component":"cognitive control concept","psychometric assessment type":"psychometric concept",
 "attachment classification":"developmental psychology concept","parenting style":"developmental psychology concept",
 "intelligence theory":"psychological theory","psychosocial stage concept":"developmental psychology concept",
 "valid inference form":"logical inference form","formal fallacy":"reasoning fallacy",
 "informal fallacy":"reasoning fallacy","topological map":"mathematical function",
 "speech act category":"philosophy of language concept","explanation theory":"philosophical theory",
 "ancient philosophical school":"philosophical movement","social epistemology concept":"epistemological concept",
 "descriptive motivational theory":"philosophical theory","epistemic injustice type":"social epistemology concept",
 "socialization process":"sociological process","interactional process":"sociological process",
 "dramaturgical concept":"interactional concept","authority type":"social organization concept",
 "deviance theory":"sociological theory","social movement theory":"sociological theory",
 "development sociology theory":"sociological theory","urban demographic process":"demographic process",
 "demographic measure":"population measure","nonprobability sampling method":"sampling method",
 "qualitative research method":"research method","survey measurement problem":"research measurement problem",
 "research inference error":"reasoning error","stratification type":"social inequality concept",
 "integer classification":"number class","number theory theorem":"mathematical theorem",
 "integration theorem":"mathematical theorem","vector calculus theorem":"mathematical theorem",
 "topological construction":"topological concept",
 "topological space property":"topological concept","analysis sequence concept":"mathematical concept",
 "differential equation type":"equation class","differential equation problem":"mathematical problem",
 "matrix data representation":"data structure","sparse matrix representation":"matrix data representation",
 "string index structure":"data structure","string data structure":"data structure",
 "network flow algorithm":"graph algorithm","string matching algorithm":"algorithm",
 "sequence algorithm":"algorithm","randomized algorithm type":"algorithm category",
 "computational complexity class":"computing concept","database normalization form":"database concept",
 "database transaction property":"database concept","database constraint":"database concept",
 "material failure criterion":"material mechanical concept","stress analysis quantity":"mechanical quantity",
 "fracture mechanics quantity":"mechanical quantity","fracture loading mode":"fracture mechanics concept",
 "corrosion mechanism":"material degradation mechanism","steel microstructure phase":"material phase",
 "steel microstructure constituent":"material microstructure feature","additive manufacturing process":"manufacturing process",
 "heat transfer dimensionless quantity":"heat transfer quantity","heat exchanger type":"heat transfer component",
 "thermodynamic state quantity":"thermodynamic quantity","thermodynamic process type":"thermodynamic process",
 "atomic orbital quantum number":"atomic structure concept","orbital node category":"atomic orbital concept",
 "molecular orbital type":"electronic structure concept","molecular orbital category":"electronic structure concept",
 "reaction energetics category":"chemical reaction category","reaction thermodynamic quantity":"thermodynamic quantity",
 "catalytic mechanism":"chemical reaction mechanism","enzyme inhibition mechanism":"enzyme regulation mechanism",
 "acid base equilibrium quantity":"chemical equilibrium quantity","coordination chemistry quantity":"chemical quantity",
 "coordination compound category":"chemical compound category",
 "noninertial force type":"mechanical force class","gravitational quantity":"physical quantity",
 "gravitational kinematic quantity":"gravitational quantity","orbital mechanics law":"physical law",
 "relativistic vector quantity":"relativistic quantity","relativistic energy quantity":"relativistic quantity",
 "relativistic gravitational quantity":"relativistic quantity","magnetic transition quantity":"physical quantity",
 "magnetic property":"physical property","circuit transient quantity":"electrical circuit quantity",
 "circuit analysis representation":"electrical circuit concept","thermal radiation law":"physical law",
 "transport law":"physical law","quantum statistical distribution":"statistical mechanics distribution",
}
@lru_cache(maxsize=1)
def parse_new():
    if set(ROWS)!=set(SOURCES) or len(ROWS)!=14:
        raise ValueError("incomplete domain coverage")
    prior=(*r44_catalog(),*r45_catalog())
    used={a:r.ident for r in prior for a in (r.ident,*r.aliases)}
    out=[]
    for domain,rows in ROWS.items():
        ref,url=SOURCES[domain]
        u=urlparse(url)
        if not ref or u.scheme!="https" or not u.netloc or u.username:
            raise ValueError("invalid source reference")
        for line in rows.strip().splitlines():
            f=line.strip().split("|")
            if len(f)!=4: raise ValueError("invalid row "+line)
            name,*aliases=f[0].split("~")
            ident,al,cat=key(name),tuple(key(a) for a in aliases),key(f[1])
            rel=[]
            for item in f[2:]:
                r,v=item.split("=",1)
                r,v=key(r),key(v)
                if r not in ROLES or len(tokens(v))<3:
                    raise ValueError("invalid role/length "+line)
                rel.append((r,v))
            if not ident or not cat or ident==cat or rel[0][0]==rel[1][0] or rel[0][1]==rel[1][1]:
                raise ValueError("invalid identity or repeated witnesses "+line)
            for a in (ident,*al):
                if a in used: raise ValueError("R44/R45/R46 identity collision "+a)
                used[a]=ident
            out.append(Concept(ident,name,al,cat,tuple((v,) for _,v in rel),tuple(rel),domain,ref,url))
    return tuple(out)
