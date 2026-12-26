# SPDX-License-Identifier: Apache-2.0
"""Independent typed human/social domain facts: advanced audit assurance."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r37h_advanced_audit_assurance",concept_rows("""
audit engagement risk~~accounting audit and reporting methods~auditor faces adverse consequence from association with client;assessment affects acceptance and continuance decisions~function=screen assurance engagement exposure
inherent limitation of audit~~accounting audit and reporting methods~professional examination depends on sampling judgment and evidence characteristics;absolute certainty generally cannot be achieved~function=explain reasonable rather than absolute assurance
performance materiality~~accounting audit and reporting methods~auditor sets lower threshold than materiality for statements as whole;buffer addresses aggregate uncorrected and undetected misstatements~function=plan extent of audit testing
dual purpose test~~accounting audit and reporting methods~single audit procedure tests both operation of control and underlying transaction value;evidence is evaluated separately for each objective~function=combine control and substantive testing
walkthrough test~~accounting audit and reporting methods~auditor traces a transaction through processing and recording steps;illustrates control design and implementation in process~function=understand transaction control flow
confirmation exception~~accounting audit and reporting methods~third party response differs from entity recorded information;auditor investigates timing errors or underlying differences~function=evaluate reliability of external confirmation
management representation letter~~accounting audit and reporting methods~management provides written confirmation of selected assertions;representations supplement other sufficient appropriate evidence~function=document management responsibilities and claims
disclaimer of opinion~~accounting audit and reporting methods~auditor cannot obtain sufficient evidence and possible effects are material and pervasive;opinion on financial statements is withheld~function=communicate severe evidence limitation
limited assurance engagement~~accounting audit and reporting methods~procedures provide lower assurance than reasonable assurance;conclusion often framed around matters coming to practitioner attention~function=report bounded assurance conclusion
agreed upon procedures engagement~~accounting audit and reporting methods~practitioner performs specified procedures agreed with engaging party;factual findings are reported for users to evaluate~function=provide evidence without an assurance conclusion
analytical review variance~~accounting audit and reporting methods~unexpected difference between recorded value and independent expectation;further inquiry assesses significance and explanation~function=detect unusual financial reporting relationships
"""),entity_rows("""

"""))
infer=G.infer
