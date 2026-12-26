# SPDX-License-Identifier: Apache-2.0
"""Independent typed human/social domain facts: market micro information."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r37h_market_micro_information",concept_rows("""
lemons market~~microeconomic market information mechanisms~buyers offer prices reflecting uncertain average quality;sellers of high quality goods may exit as prices fall~function=explain adverse selection in quality markets
separating equilibrium~~microeconomic market information mechanisms~different private types choose different credible signals;receiver infers type from observed action~function=analyze revelation through signaling
semi separating equilibrium~~microeconomic market information mechanisms~some private types mix over signal choices;receiver updates type probabilities without perfect separation~function=analyze partially revealing signals
single crossing condition~~microeconomic market information mechanisms~relative marginal tradeoffs vary monotonically across private types;sorting incentives can order contract choices~function=characterize implementable private information allocations
incentive compatibility~~microeconomic market information mechanisms~agents prefer prescribed reports or actions given mechanism rules;truthful type revelation is optimal under stated constraints~function=design mechanisms robust to strategic choice
moral hazard in teams~~microeconomic market information mechanisms~individual effort affects shared output but effort is hard to observe;team members may exploit shared residual incentives~function=explain underprovision of individual effort
multitask principal agent problem~~microeconomic market information mechanisms~agent performs several activities with different observability;strong incentive on measured tasks can divert effort~function=analyze distortion from selective performance incentives
ratchet effect~~microeconomic market information mechanisms~agent anticipates future targets increase after current strong performance;withholding current effort can protect future rents~function=explain dynamic target manipulation
career concerns model~~microeconomic market information mechanisms~current performance affects future beliefs about worker ability;reputation changes future labor market rewards~function=model implicit dynamic incentives
yardstick competition~~microeconomic market information mechanisms~performance standards compare similar delegated units;relative evaluation can reveal efficiency under common shocks~function=reduce regulatory information disadvantages
"""),entity_rows("""

"""))
infer=G.infer
