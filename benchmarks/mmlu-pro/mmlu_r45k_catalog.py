# SPDX-License-Identifier: Apache-2.0
"""Independently authored, source-linked, domain-separated R45 declarations.

Every ordinary record has one identity, one direct type, and two separately
named positive witnesses. Values are concise original paraphrases, not
benchmark materials. References designate audit destinations, not verified
citations to every individual assertion.
"""
from mmlu_r44k_relationships import Concept, ROLES, key, norm, tokens, catalog as old_catalog
from mmlu_r44k_catalog import SOURCES as OLD_SOURCES
from mmlu_r45k_biology import ROWS as BIOLOGY
from mmlu_r45k_business import ROWS as BUSINESS
from mmlu_r45k_chemistry import ROWS as CHEMISTRY, ELEMENTS
from mmlu_r45k_computer import ROWS as COMPUTER
from mmlu_r45k_economics import ROWS as ECONOMICS
from mmlu_r45k_engineering import ROWS as ENGINEERING
from mmlu_r45k_health import ROWS as HEALTH
from mmlu_r45k_history import ROWS as HISTORY
from mmlu_r45k_law import ROWS as LAW
from mmlu_r45k_mathematics import ROWS as MATHEMATICS
from mmlu_r45k_other import ROWS as OTHER
from mmlu_r45k_philosophy import ROWS as PHILOSOPHY
from mmlu_r45k_physics import ROWS as PHYSICS
from mmlu_r45k_psychology import ROWS as PSYCHOLOGY

ROWS = dict(zip(("biology","business","chemistry","computer science","economics",
                 "engineering","health","history","law","mathematics","other",
                 "philosophy","physics","psychology"),
                (BIOLOGY,BUSINESS,CHEMISTRY,COMPUTER,ECONOMICS,ENGINEERING,
                 HEALTH,HISTORY,LAW,MATHEMATICS,OTHER,PHILOSOPHY,PHYSICS,PSYCHOLOGY)))
SOURCES = dict(OLD_SOURCES)
SOURCES.update({
    "computer science": ("NIST Dictionary of Algorithms and Data Structures", "https://xlinux.nist.gov/dads/"),
    "business": ("OpenStax Principles of Accounting; Business subjects", "https://openstax.org/subjects/business"),
    "other": ("OpenStax Introduction to Sociology and Anthropology", "https://openstax.org/subjects/social-sciences"),
    "history": ("OpenStax World History", "https://openstax.org/subjects/humanities"),
    "philosophy": ("Stanford Encyclopedia of Philosophy", "https://plato.stanford.edu/"),
})
ELEMENT_SOURCE = ("IUPAC Periodic Table of Elements", "https://iupac.org/what-we-do/periodic-table-of-elements/")
# These are scope-preserving subtype edges, not inference over causal or
# functional relations. Never infer a property on the basis of a parent's facts.
PARENTS = {
    "plant cell organelle":"cell organelle", "cell organelle":"cell structure",
    "nuclear structure":"cell structure", "plant cell junction":"cell junction",
    "animal cell junction":"cell junction", "cytoskeletal filament":"cell structure",
    "passive transport process":"membrane transport process",
    "vesicular transport process":"membrane transport process",
    "endocytosis type":"vesicular transport process",
    "genetic drift mechanism":"evolutionary mechanism",
    "natural selection pattern":"evolutionary mechanism",
    "phylogenetic grouping":"evolutionary concept",
    "balance sheet asset":"accounting item","balance sheet liability":"accounting item",
    "contra asset account":"accounting item", "shareholders equity component":"accounting item",
    "liquidity ratio":"financial ratio","leverage ratio":"financial ratio",
    "solvency ratio":"financial ratio","profitability ratio":"financial ratio",
    "efficiency ratio":"financial ratio","financial ratio":"financial measure",
    "cost assignment type":"cost accounting concept","cost behavior type":"cost accounting concept",
    "cost allocation method":"cost accounting method","cost accumulation method":"cost accounting method",
    "equity security":"financial security","debt security":"financial security",
    "collision resolution method":"hashing concept","open addressing method":"collision resolution method",
    "linear data structure":"data structure","associative data structure":"data structure",
    "tree data structure":"data structure","linked list type":"linear data structure",
    "shortest path algorithm":"graph algorithm", "spanning tree algorithm":"graph algorithm",
    "graph search method":"graph algorithm",
    "finite automaton type":"computation model", "compiler phase":"compiler task",
    "ionic species":"chemical species","acid base species":"chemical species",
    "redox reaction role":"chemical reaction role", "covalent bonding type":"chemical bonding type",
    "titration concept":"analytical chemistry concept",
    "colligative property":"solution property","hydrocarbon class":"organic compound class",
    "chemical element":"chemical species","organic functional group":"organic chemistry concept",
    "demand classification":"consumer choice concept","demand relationship":"consumer choice concept",
    "consumer choice quantity":"consumer choice concept",
    "market failure type":"market economics concept","public finance concept":"economic policy concept",
    "trade policy instrument":"economic policy instrument","price regulation":"economic policy instrument",
    "market policy instrument":"economic policy instrument",
    "labor market unemployment category":"labor market concept",
    "operating system execution abstraction":"operating system concept",
    "memory management technique":"operating system concept","synchronization primitive":"concurrency concept",
    "crystal defect":"material microstructure feature","crystal line defect":"crystal defect",
    "elastic material property":"material mechanical property",
    "mechanical bearing type":"machine component","plain bearing type":"mechanical bearing type",
    "gear type":"machine component","shaft transmission component":"machine component",
    "heat transfer mode":"heat transfer concept","heat transfer quantity":"heat transfer concept",
    "fluid flow regime":"fluid mechanics concept","fluid dynamics dimensionless quantity":"fluid mechanics concept",
    "controller mode":"control system concept","control architecture":"control system concept",
    "synovial joint component":"joint component","bone cell type":"cell type","bone tissue type":"connective tissue type",
    "epithelial tissue type":"basic tissue type","cartilage tissue type":"connective tissue type",
    "neural structure":"nervous system structure","glial cell type":"cell type",
    "brain region":"nervous system structure","brainstem region":"brain region",
    "brain commissure":"nervous system structure",
    "retinal cell type":"sensory cell type","white blood cell type":"immune cell type",
    "adaptive immune cell type":"immune cell type","immune cell type":"cell type",
    "nephron segment":"renal structure","renal tubular structure":"renal structure",
    "historical European polity":"historical polity","historical imperial polity":"historical polity",
    "ancient empire":"historical polity","historical African polity":"historical polity",
    "medieval imperial polity":"historical imperial polity","historical South Asian empire":"historical imperial polity",
    "US preclusion doctrine":"US procedural concept","US criminal procedure standard":"US procedural concept",
    "constitutional legal doctrine":"constitutional legal concept","criminal proof standard":"proof standard",
    "civil proof standard":"proof standard","contract formation concept":"contract law concept",
    "contract validity doctrine":"contract law concept","contract remedy":"legal remedy",
    "equitable remedy":"legal remedy","negligence legal concept":"tort law concept",
    "tort liability concept":"tort law concept",
    "number class":"mathematical concept","set construction":"set theory concept",
    "set operation":"set theory concept","set function property":"set function concept",
    "algebraic structure":"mathematical structure","analysis function property":"mathematical property",
    "analysis series property":"mathematical property","analysis theorem":"mathematical theorem",
    "linear algebra matrix property":"mathematical property","linear algebra matrix type":"matrix category",
    "social group category":"social group concept","status category":"sociological concept",
    "social mobility category":"social mobility concept","social mobility concept":"sociological concept",
    "anthropological ritual type":"anthropological concept","subsistence strategy":"anthropological concept",
    "archaeological material category":"archaeology concept","linguistic field":"linguistics concept",
    "phonological unit":"linguistic unit","speech sound unit":"linguistic unit",
    "probability sampling method":"sampling method",
    "measurement reliability type":"research measurement property",
    "epistemological orientation":"epistemological position","epistemological justification theory":"epistemological theory",
    "metaethical position":"philosophical position","metaethical theory":"philosophical theory",
    "metaphysical position":"philosophical position","metaphysical orientation":"philosophical position",
    "philosophy of mind position":"philosophical position","utilitarian theory":"normative ethical theory",
    "political philosophical theory":"philosophical theory","philosophy of science position":"philosophical position",
    "mechanical vector quantity":"mechanical quantity","mechanical scalar quantity":"mechanical quantity",
    "kinematic vector quantity":"kinematic quantity","kinematic scalar quantity":"kinematic quantity",
    "rotational kinematic quantity":"kinematic quantity","mechanical energy quantity":"mechanical quantity",
    "mechanical conservation law":"physical law","classical mechanical law":"physical law",
    "mechanical force class":"force category","contact force type":"force category",
    "oscillation quantity":"physical quantity","wave quantity":"physical quantity",
    "oscillation phenomenon":"physical phenomenon","wave phenomenon":"physical phenomenon",
    "electromagnetic phenomenon":"physical phenomenon","optical phenomenon":"physical phenomenon",
    "electromagnetic vector quantity":"electromagnetic quantity","electromagnetic scalar quantity":"electromagnetic quantity",
    "electromagnetic circuit quantity":"electromagnetic quantity","electrical circuit quantity":"electromagnetic quantity",
    "circuit analysis law":"electromagnetic law","electromagnetic law":"physical law",
    "excitatory neural process":"electrophysiological process",
    "associative learning mechanism":"learning mechanism","operant consequence type":"operant learning concept",
    "classical conditioning component":"associative learning concept",
    "sensory memory type":"memory system concept","declarative memory category":"memory system concept",
    "nondeclarative memory category":"memory system concept","memory interference type":"memory phenomenon",
    "memory retrieval method":"memory process","serial position pattern":"memory phenomenon",
    "judgment heuristic":"judgment concept","attribution bias":"cognitive bias",
    "social influence mechanism":"social influence phenomenon","social performance phenomenon":"social psychology phenomenon",
}

def periodic_elements():
    """Case-sensitive symbols and fixed atomic numbers from table order."""
    result = []
    for number, raw in enumerate(ELEMENTS.strip().splitlines(), 1):
        symbol,name=raw.strip().split()
        aliases={"Aluminium":("aluminum",),"Caesium":("cesium",),
                 "Sulfur":("sulphur",)}.get(name,())
        result.append((key(name),name,aliases,number,symbol))
    if len(result)!=118 or len({r[4] for r in result})!=118 or len({r[0] for r in result})!=118:
        raise ValueError("periodic table identity inventory")
    return tuple(result)

def parse_new():
    if set(ROWS)!=set(SOURCES) or len(ROWS)!=14:
        raise ValueError("14-domain source coverage required")
    out=[]
    imported={}
    for r in old_catalog():
        for identity in (r.ident,*r.aliases):
            imported[identity]=r.ident
    names=dict(imported)
    for domain,block in ROWS.items():
        ref, url = SOURCES[domain]
        for raw in block.strip().splitlines():
            line=raw.strip()
            if not line: continue
            fs=line.split("|")
            if len(fs)!=4:
                raise ValueError("four fields required: "+line)
            identity,category,*pairs=fs
            n,*aliases=identity.split("~")
            ident=key(n); al=tuple(key(a) for a in aliases)
            rel=[]
            for pair in pairs:
                role,value=pair.split("=",1)
                role=key(role);value=norm(value)
                if role not in ROLES or len(tokens(value))<3:
                    raise ValueError("invalid role or short feature: "+line)
                rel.append((role,key(value)))
            if not ident or not category or ident==key(category) or rel[0][0]==rel[1][0] or rel[0][1]==rel[1][1]:
                raise ValueError("independent relation witnesses required: "+line)
            for a in (ident,*al):
                if a in names:
                    raise ValueError("R44/R45 identity or alias collision: "+a)
                names[a]=ident
            out.append(Concept(ident,n,al,key(category),tuple((v,) for _,v in rel),tuple(rel),
                               domain,ref,url))
    ref,url=ELEMENT_SOURCE
    for ident,name,al,number,symbol in periodic_elements():
        for a in (ident,*al):
            if a in names:
                raise ValueError("periodic identity collision: "+a)
            names[a]=ident
        # Element symbol is separately handled with case-sensitive grammar.
        # These two representations are not counted as ordinary definitions.
        out.append(Concept(ident,name,al,"chemical element",
                  ((f"atomic number is {number}",),(f"chemical symbol is {symbol}",)),
                  (("atomic number",str(number)),("chemical symbol",symbol)),
                  "chemistry",ref,url))
    return tuple(out)
