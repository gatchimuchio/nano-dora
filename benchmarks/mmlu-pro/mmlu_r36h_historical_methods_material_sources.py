# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: historical methods material sources."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r36h_historical_methods_material_sources",concept_rows("""
paleography historical method~~historical evidence and methods concepts~historical handwriting forms are examined systematically;script changes help date read and contextualize manuscripts~function=interpret handwritten historical records
diplomatics historical method~~historical evidence and methods concepts~document form formula and transmission features are analyzed;conventions help assess authenticity and function~function=evaluate documentary origin and evidential status
codicology manuscript study~~historical evidence and methods concepts~physical construction of manuscript is investigated;quires bindings paper and layout reveal production history~function=reconstruct material history of manuscript
prosopography historical method~~historical evidence and methods concepts~collective biographical features of defined group are assembled;recurrent relationships and social patterns emerge across members~function=study groups through structured biographies
regressive method history~~historical evidence and methods concepts~later well documented evidence guides cautiously backward investigation;earlier conditions are reconstructed while accounting for change~function=investigate poorly documented historical periods
serial history method~~historical evidence and methods concepts~repeated comparable records are analyzed across time;series reveal patterns beyond unique narrative events~function=study long term historical variation
historical price series~~historical evidence and methods concepts~recorded prices are standardized by commodity units and context;comparable sequences support analysis of changing purchasing conditions~function=reconstruct economic evolution
palimpsest manuscript~~historical evidence and methods concepts~earlier writing is erased or obscured and surface reused;underlying traces may remain detectable~function=identify layered textual transmission
provenance archival principle~~historical evidence and methods concepts~records are linked to creating organization or person;context of original production is preserved~function=maintain evidential relationship among records
original order archival principle~~historical evidence and methods concepts~records arrangement by creator is preserved where possible;organization reveals activity and relationships~function=retain context of archival use
historical context collapse~~historical evidence and methods concepts~description applies later categories without preserving original semantic and institutional setting;meaning changes across temporal frames~function=identify anachronistic interpretation risk
source dependency criticism~~historical evidence and methods concepts~multiple apparent witnesses derive from same earlier source;agreement is not treated as fully independent corroboration~function=assess independence of historical evidence
argument from silence history~~historical evidence and methods concepts~absence of expected mention is used as evidence;strength depends on whether source would likely report event~function=evaluate evidential significance of omission
"""),entity_rows("""

"""))
infer=G.infer
