# SPDX-License-Identifier: Apache-2.0
"""Independent typed concept knowledge: linguistic typology."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows
G=KnowledgeGraph("r34h_linguistic_typology",concept_rows("""
nominative accusative alignment~~linguistic typology~intransitive subject patterned with transitive agent;transitive patient receives distinct grammatical treatment~function=classify argument alignment by subject grouping
ergative absolutive alignment~~linguistic typology~intransitive subject patterned with transitive patient;transitive agent receives distinct grammatical treatment~function=classify argument alignment by absolutive grouping
split ergativity~~linguistic typology~grammatical alignment varies according to tense aspect person or other conditions;ergative pattern occurs only in subset of constructions~function=describe conditioned alignment variation
active stative alignment~~linguistic typology~intransitive subjects pattern differently according to semantic agency or control;some align with transitive agents and others with transitive patients~function=classify semantically conditioned subject alignment
head marking~~linguistic typology~grammatical relationship marked on governing element;possessor relation may be encoded on possessed noun~function=identify locus of dependency marking
dependent marking~~linguistic typology~grammatical relationship marked on dependent element;possessor or noun phrase may bear case marker~function=identify dependent locus of grammatical marking
double marking~~linguistic typology~grammatical relationship marked on both head and dependent;agreement and case can co occur~function=describe redundant dependency marking
zero marking~~linguistic typology~grammatical relationship lacks overt morphological marking on relevant elements;structural relationship inferred by other means~function=classify absence of overt dependency morphology
antipassive construction~~linguistic typology~transitive agent becomes absolutive-like argument in ergative language;patient demoted or omitted~function=alter transitive alignment and argument status
applicative construction~~linguistic typology~oblique semantic participant promoted to core object status;verb morphology may introduce beneficiary or instrument argument~function=increase core argument accessibility
causative construction~~linguistic typology~new causer argument introduced into predicate structure;original participant undergoes or performs caused event~function=represent caused event and argument increase
noun incorporation~~linguistic typology~nominal stem combined within verbal complex;incorporated noun typically loses independent syntactic status~function=describe integration of nominal participant into verb
serial verb construction~~linguistic typology~multiple verbs form single clause without overt coordination or subordination;verbs jointly describe linked event structure~function=classify multiclausal-like predicate sequences
switch reference marking~~linguistic typology~morphology indicates whether subjects of connected clauses are same or different;reference relation tracked across clauses~function=encode subject continuity across discourse
evidentiality category~~linguistic typology~grammatical marker indicates information source such as direct observation inference or report;distinguished from degree of certainty~function=encode speaker information source
mirative grammatical category~~linguistic typology~markers express unexpected or newly realized information;speaker signals surprise relative to prior expectations~function=encode unexpected realization
inclusive exclusive distinction~~linguistic typology~first person plural distinguishes inclusion of addressee;exclusive form omits addressee from reference~function=classify addressee inclusion in pronouns
obviation marking~~linguistic typology~third person referents differentiated by discourse prominence;proximate and obviative roles clarify reference~function=track distinct third person participants
polypersonal agreement~~linguistic typology~verb morphologically indexes multiple arguments;subject and object features jointly marked on predicate~function=encode agreement with multiple grammatical participants
differential object marking~~linguistic typology~object marking varies with animacy definiteness or discourse properties;some direct objects receive overt marking while others do not~function=describe selective grammatical object marking
"""),())
infer=G.infer
