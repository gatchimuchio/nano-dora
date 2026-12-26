# SPDX-License-Identifier: Apache-2.0
"""Independent typed human/social domain facts: obligations remedies equity."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r37h_obligations_remedies_equity",concept_rows("""
condition precedent~~contract and equity concepts~event must occur before specified contractual duty becomes due;condition controls onset of obligation~function=identify trigger for performance obligation
condition subsequent~~contract and equity concepts~defined event terminates or discharges existing contractual obligation;duty continues until terminating condition occurs~function=identify trigger ending an existing duty
concurrent conditions~~contract and equity concepts~each party performance is due simultaneously under agreement;each readiness to perform relates to other's performance obligation~function=coordinate reciprocal exchange timing
adequate assurance of performance~~contract and equity concepts~party with reasonable grounds for insecurity requests assurance of future performance;requirement and consequences depend on governing commercial law~function=manage uncertainty about contractual performance
novation agreement~~contract and equity concepts~consenting parties substitute new obligation or party and discharge previous obligation;distinguished from simple assignment by release of original obligation~function=replace contractual duty structure
delegation of performance~~contract and equity concepts~obligor entrusts performance to another person;original liability may remain absent agreed discharge~function=transfer execution of contractual duty
quantum meruit claim~~contract and equity concepts~claim seeks reasonable value of services provided;availability depends on applicable legal basis and circumstances~function=measure value of uncompensated services
constructive notice~~contract and equity concepts~law treats person as knowing fact discoverable through required inquiry or record;legal consequence arises despite absence of actual awareness~function=allocate responsibility for accessible information
inquiry notice~~contract and equity concepts~observed circumstance would prompt reasonable investigation;person may be charged with facts proper inquiry reveals~function=define consequences of warning information
tracing remedy~~contract and equity concepts~claimant identifies substitute assets representing original property;equitable rules may permit claim to proceeds under conditions~function=follow property value through transactions
equitable lien~~contract and equity concepts~equity recognizes security like interest over identified property;interest supports satisfaction of obligation from that property~function=secure claim against particular asset
"""),entity_rows("""

"""))
infer=G.infer
