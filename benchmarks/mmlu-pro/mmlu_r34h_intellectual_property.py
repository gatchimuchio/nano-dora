# SPDX-License-Identifier: Apache-2.0
"""Independent typed concept knowledge: intellectual property."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows
G=KnowledgeGraph("r34h_intellectual_property",concept_rows("""
patent novelty requirement~~intellectual property law~claimed invention differs from prior art;single prior disclosure does not anticipate claimed combination~function=evaluate newness of invention
inventive step requirement~~intellectual property law~claimed invention is not obvious to skilled person in relevant field;assessed against state of art under applicable standard~function=distinguish inventive contribution from routine development
enablement requirement~~intellectual property law~patent specification teaches skilled person how to make and use claimed invention;disclosure sufficient across relevant claimed scope~function=ensure public instructional disclosure
patent claim construction~~intellectual property law~language defining boundaries of patented invention is interpreted;scope determined using claim text and pertinent evidence~function=identify legal scope of claimed invention
prior art search~~intellectual property law~publicly available earlier technical disclosures examined;relevant information used to evaluate novelty or inventive step~function=locate earlier technical teachings
patent exhaustion~~intellectual property law~authorized sale limits further assertion of patent rights over particular sold article;right holder has received authorized first disposition~function=distinguish re-sale from making new patented articles
trademark distinctiveness~~intellectual property law~sign distinguishes commercial source of goods or services;strength depends on relation to identified product~function=classify source identifying signs
suggestive trademark~~intellectual property law~mark indirectly suggests product qualities requiring imagination;not immediately descriptive of goods or services~function=describe inherently distinctive suggestion
arbitrary trademark~~intellectual property law~ordinary word used in unrelated commercial context;meaning has no natural descriptive relationship to designated goods~function=classify unrelated source identifying word
fanciful trademark~~intellectual property law~coined term invented as commercial source identifier;word lacks ordinary lexical meaning before branded usage~function=classify invented source sign
genericized trademark~~intellectual property law~designation becomes common name for product category rather than source;ceases to distinguish single commercial origin~function=identify loss of source distinctiveness
trademark dilution~~intellectual property law~famous mark distinctiveness or reputation harmed even without typical confusion;blurring or tarnishment may be recognized under specific regimes~function=protect exceptional source identifiers
likelihood of confusion~~intellectual property law~consumer may incorrectly believe goods share source affiliation or sponsorship;mark similarity and market context are assessed~function=evaluate mistaken source identification
copyright fixation~~intellectual property law~work embodied in sufficiently stable tangible medium under some copyright systems;transitory expression may not satisfy required fixation~function=define eligible embodiment
idea expression distinction~~intellectual property law~copyright protects original expression not underlying ideas procedures or facts;others may independently express same ideas~function=delimit protected creation
moral rights authorship~~intellectual property law~author claims attribution or objects to prejudicial distortion under applicable law;personal relationship to work distinct from economic rights~function=protect authorial identification and integrity
trade secret misappropriation~~intellectual property law~protected confidential commercial information acquired or used improperly;duties or improper acquisition govern wrongfulness~function=describe unauthorized exploitation of secret information
independent invention defense in trade secret law~~intellectual property law~person develops information without improper access or use;same technical knowledge reached legitimately~function=distinguish independent creation from misappropriation
passing off~~intellectual property law~misrepresentation of goods or services as connected to another source damages goodwill;typically requires goodwill misrepresentation and damage under common law~function=prevent deceptive appropriation of goodwill
collective trademark~~intellectual property law~mark indicates membership in association or characteristic of members goods;use controlled under organization rules~function=identify qualifying association membership
"""),())
infer=G.infer
