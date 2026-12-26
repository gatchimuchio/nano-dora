# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: philosophy scientific explanation."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r36h_philosophy_scientific_explanation",concept_rows("""
deductive nomological explanation~~philosophy of scientific explanation concepts~explanandum is logically derived from lawlike statements and initial conditions;deduction supplies explanation under covering law model~function=represent explanation through lawful derivation
inductive statistical explanation~~philosophy of scientific explanation concepts~lawlike statistical premises confer high probability on outcome;conclusion need not follow deductively~function=characterize probability based covering law explanation
statistical relevance explanation~~philosophy of scientific explanation concepts~factor explains outcome when it changes relevant statistical probability;high absolute probability is not required~function=identify explanatory probability dependency
causal mechanical explanation~~philosophy of scientific explanation concepts~phenomenon is explained through organized causal processes producing it;mechanism distinguishes causal from merely predictive relation~function=explain how outcome is generated
interventionist explanation causation~~philosophy of scientific explanation concepts~changing putative cause under suitable intervention changes effect;counterfactual dependency informs explanatory relation~function=analyze causal explanatory relevance
contrastive explanation~~philosophy of scientific explanation concepts~why one outcome occurred instead of specified alternative is asked;contrast class changes which factors are relevant~function=preserve explanatory question scope
pragmatic theory explanation~~philosophy of scientific explanation concepts~explanatory request depends on contrast and contextual relevance relation;same information can answer different why questions differently~function=analyze contextual selection of explanation
idealization galilean~~philosophy of scientific explanation concepts~model intentionally simplifies or distorts actual features;distortion helps isolate or analyze targeted factors~function=describe deliberate simplifying model assumptions
idealization minimalist~~philosophy of scientific explanation concepts~model includes only factors taken to make relevant difference to phenomenon;details are omitted because not needed for specified explanatory purpose~function=isolate explanatory structure
robustness analysis modeling~~philosophy of scientific explanation concepts~conclusion is compared across models varying simplifying assumptions;persistence supports independence from particular model choice~function=test dependence on modeling assumptions
multiple models idealization~~philosophy of scientific explanation concepts~different models represent same system for different purposes;incompatible simplifications can each be useful in defined scope~function=analyze complementary model representations
explanatory asymmetry~~philosophy of scientific explanation concepts~two quantities may allow reciprocal derivation but only one explains other;causal or relevance direction is not captured by deduction alone~function=distinguish prediction from explanation
underdetermination contrastive~~philosophy of scientific explanation concepts~available evidence is compatible with multiple competing theories;empirical fit alone may not uniquely identify theory~function=identify evidential limitation
auxiliary hypothesis problem~~philosophy of scientific explanation concepts~test prediction depends on theory together with auxiliary assumptions;failed prediction leaves individual premise revision underdetermined~function=examine attribution of experimental failure
theory ladenness observation~~philosophy of scientific explanation concepts~conceptual and instrumental assumptions influence observational description;observation is not identical to uninterpreted sensory input~function=analyze role of theoretical context in evidence
"""),entity_rows("""

"""))
infer=G.infer
