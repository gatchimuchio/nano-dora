# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: industrial regulatory economics."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r36h_industrial_regulatory_economics",concept_rows("""
predatory pricing test~~regulation and industrial organization mechanisms~temporary below cost pricing is paired with plausible recoupment;competitive harm requires a credible future recovery path~function=distinguish exclusionary pricing claims
essential facility access~~regulation and industrial organization mechanisms~a difficult to replicate upstream input is needed downstream;access conditions influence competition in related markets~function=analyze bottleneck access regulation
two sided market~~regulation and industrial organization mechanisms~intermediary serves mutually interacting user groups;value on each side depends on participation on other side~function=explain cross group pricing and adoption
singlehoming~~regulation and industrial organization mechanisms~participant affiliates with one platform in relevant market;cross side access may require the chosen intermediary~function=describe exclusivity in platform participation
tipping market~~regulation and industrial organization mechanisms~positive network feedback strengthens installed base advantage;adoption can converge to one dominant standard~function=explain winner concentration under feedback
interchange fee~~regulation and industrial organization mechanisms~payment is transferred between acquiring and issuing institutions;fee structure affects costs and rewards on different payment sides~function=analyze payment platform pricing balance
rate of return regulation~~regulation and industrial organization mechanisms~allowed revenue follows approved investment base and target return;regulated profit depends on capital accounting~function=describe cost based return regulation
averch johnson effect~~regulation and industrial organization mechanisms~regulated return exceeds cost of capital;firm substitutes excessive capital for other inputs~function=explain distortion under allowed return regulation
price cap regulation~~regulation and industrial organization mechanisms~permitted price trajectory is fixed for a period;cost savings can become retained profit before reset~function=provide incentives for cost reduction
yardstick regulation~~regulation and industrial organization mechanisms~allowed reimbursement uses performance of comparable firms;own reported costs have limited direct effect on allowed payment~function=reduce information rents in monopoly regulation
ramsey pricing~~regulation and industrial organization mechanisms~markups vary inversely with demand elasticity under separate market assumptions;budget requirement restricts welfare maximization~function=allocate recovery of common fixed cost across users
universal service obligation~~regulation and industrial organization mechanisms~provider must offer coverage to designated population or area;commercially unattractive users may receive mandated access~function=promote broad service availability
merger upward pricing pressure~~regulation and industrial organization mechanisms~lost sales to merging partner are partly recaptured;postmerger unilateral price incentives depend on diversion and margin~function=screen unilateral merger price incentives
"""),entity_rows("""

"""))
infer=G.infer
