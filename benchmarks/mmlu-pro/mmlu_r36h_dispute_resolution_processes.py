# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: dispute resolution processes."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r36h_dispute_resolution_processes",concept_rows("""
interest based bargaining~~negotiation and dispute resolution concepts~parties investigate underlying needs behind stated demands;tradeoffs can satisfy multiple interests rather than split positions~function=create jointly beneficial settlement
positional bargaining~~negotiation and dispute resolution concepts~participants anchor on stated proposals and concessions;negotiation focuses on distribution of requested terms~function=characterize demand centered negotiation
best alternative to negotiated agreement~~negotiation and dispute resolution concepts~party identifies strongest feasible option outside current deal;alternative sets reference for accepting agreement~function=assess walkaway value
reservation point negotiation~~negotiation and dispute resolution concepts~least acceptable agreement value is determined by outside option and considerations;proposal below threshold should be rejected under model~function=set acceptance boundary
zone of possible agreement~~negotiation and dispute resolution concepts~buyer maximum and seller minimum acceptable terms overlap;deal may exist within compatible acceptance range~function=identify feasible settlement interval
integrative bargaining~~negotiation and dispute resolution concepts~different priorities allow exchanging issues of differing relative value;joint surplus can increase through package design~function=create value through issue tradeoffs
distributive bargaining~~negotiation and dispute resolution concepts~fixed contested surplus is divided among parties;one party gain corresponds to other loss in simplified model~function=allocate fixed bargaining pie
logrolling negotiation~~negotiation and dispute resolution concepts~party concedes lower priority issue for concession on higher priority issue;mutual differential priorities create gains~function=design mutually advantageous package concessions
contingent contract negotiation~~negotiation and dispute resolution concepts~future payment or obligation depends on later observable outcome;parties differing forecasts can agree on conditional terms~function=bridge disagreement about uncertain future states
objective criteria negotiation~~negotiation and dispute resolution concepts~external accepted standards frame evaluation of proposals;fairness discussion relies less on relative bargaining power~function=anchor settlement in shared standards
facilitative mediation~~negotiation and dispute resolution concepts~neutral assists communication and party generated options;mediator ordinarily does not impose settlement~function=enable voluntary agreement
evaluative mediation~~negotiation and dispute resolution concepts~neutral may assess legal or factual strengths and likely outcomes;parties retain decision whether to settle~function=assist informed settlement evaluation
transformative mediation~~negotiation and dispute resolution concepts~process emphasizes party empowerment and mutual recognition;relationship change matters beyond immediate settlement~function=support agency and improved interaction
arbitration agreement scope~~negotiation and dispute resolution concepts~contractual provision determines which disputes are referred to arbitration;jurisdiction depends on covered claims and applicable law~function=define arbitral authority boundary
competence competence arbitration~~negotiation and dispute resolution concepts~arbitral tribunal can rule on its own jurisdiction under applicable framework;court review may occur at prescribed stage~function=allocate initial jurisdictional decision
separability arbitration clause~~negotiation and dispute resolution concepts~arbitration agreement is treated as distinct from main contract;invalidity allegation against main contract need not invalidate arbitration clause~function=preserve dispute mechanism during contract challenge
"""),entity_rows("""

"""))
infer=G.infer
