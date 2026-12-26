# SPDX-License-Identifier: Apache-2.0
"""Independent typed concept knowledge: audit assurance."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows
G=KnowledgeGraph("r34h_audit_assurance",concept_rows("""
audit assertion completeness~~accounting audit and assurance~financial records include all transactions and balances that should be recorded;focus on omission of required items~function=test whether records omit material items
audit assertion occurrence~~accounting audit and assurance~recorded transactions actually took place and pertain to entity;focus on fictitious or irrelevant recorded transactions~function=test whether recorded events genuinely occurred
audit assertion cutoff~~accounting audit and assurance~transaction recorded in correct accounting period;tests timing around reporting boundary~function=verify proper period allocation
audit assertion rights and obligations~~accounting audit and assurance~entity holds rights to reported assets and is responsible for reported liabilities;concern with ownership or obligation rather than physical existence~function=verify entity entitlement and responsibility
audit assertion valuation~~accounting audit and assurance~assets liabilities and equity included at appropriate amounts;measurement adjustments properly accounted for~function=verify appropriateness of recorded measurement
audit sampling risk~~accounting audit and assurance~sample based conclusion differs from full population conclusion;selection of limited observations creates uncertainty~function=quantify risk from sampling
tolerable misstatement~~accounting audit and assurance~maximum misstatement for audit sampling procedure considered acceptable;used in planning sample relative to performance materiality~function=set audit sample error threshold
audit reperformance~~accounting audit and assurance~auditor independently executes procedure originally performed by entity;checks operation of control or calculation~function=obtain direct independent procedural evidence
audit tracing~~accounting audit and assurance~source documents followed forward into accounting records;direction tests whether underlying transactions were recorded~function=test completeness of ledger entries
audit vouching~~accounting audit and assurance~recorded entries followed backward to supporting documents;direction tests validity of recorded transactions~function=test occurrence of entries
positive confirmation request~~accounting audit and assurance~external respondent asked to respond regardless of agreement;reply sought whether information correct or not~function=obtain explicit third party confirmation
negative confirmation request~~accounting audit and assurance~external respondent asked to reply only if disagrees;nonresponse is weaker individual evidence~function=obtain limited external confirmation
control deficiency~~accounting audit and assurance~control design or operation fails to prevent or detect misstatements timely;weakness in internal control framework~function=identify control inadequacy
walkthrough of transaction~~accounting audit and assurance~follow representative transaction from initiation through reporting;combine inquiry observation and document inspection~function=understand process and control flow
subsequent events review~~accounting audit and assurance~transactions and events after reporting date examined before audit report;financial statement adjustment or disclosure considered~function=assess material post reporting developments
going concern assessment~~accounting audit and assurance~ability of entity to continue operations evaluated;material uncertainty may require reporting disclosure~function=assess continuity assumption
qualified audit opinion~~accounting audit and assurance~material issue exists but effects are not pervasive;auditor issues modified opinion with bounded qualification~function=communicate material bounded departure
adverse audit opinion~~accounting audit and assurance~identified misstatements both material and pervasive;financial statements do not present fairly under applicable framework~function=communicate pervasive material misstatement
disclaimer of audit opinion~~accounting audit and assurance~sufficient appropriate evidence cannot be obtained with possible material pervasive effects;auditor does not express opinion~function=communicate inability to form opinion
emphasis of matter paragraph~~accounting audit and assurance~draws attention to issue already appropriately presented or disclosed;matter fundamental to users understanding without modifying opinion~function=highlight important reported matter
"""),())
infer=G.infer
