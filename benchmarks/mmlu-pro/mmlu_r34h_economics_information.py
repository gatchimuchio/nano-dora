# SPDX-License-Identifier: Apache-2.0
"""Independent typed concept knowledge: economics information."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows
G=KnowledgeGraph("r34h_economics_information",concept_rows("""
cheap talk equilibrium~~information economics~costless nonbinding messages precede decisions;credibility depends on shared interests rather than direct penalties~function=analyze communication without enforceable commitments
costly signaling~~information economics~observable signal has differential cost across hidden types;high quality types can distinguish themselves when lower quality types find imitation expensive~function=explain revelation through differential signal cost
pooling equilibrium~~information economics~different private information types select identical observable action;receiver cannot infer type from that action~function=characterize indistinguishable hidden types
partially separating equilibrium~~information economics~some types use overlapping strategies while others separate;observations convey incomplete information about type~function=characterize incomplete revelation
incentive compatibility constraint~~information economics~agent finds truthful revelation or prescribed action individually optimal;misreporting or deviation does not improve private payoff~function=align mechanism with private incentives
participation constraint~~information economics~offered contract yields expected utility at least outside option;individual willingly accepts rather than declines contract~function=ensure voluntary contract acceptance
information rent~~information economics~agent privately gains from information advantage;mechanism must leave surplus to induce truthful choice~function=measure surplus due to private information
winner curse~~information economics~winner of common value auction disproportionately selected from optimistic estimates;winning reveals adverse information about valuation estimate~function=explain conditional estimation bias in auctions
revelation principle~~information economics~any implemented equilibrium outcome can be implemented by a truthful direct mechanism under corresponding assumptions;types reported directly and incentive compatible~function=simplify mechanism analysis
envelope theorem economics~~information economics~derivative of optimized value with respect to parameter evaluated at optimal choice;first order choice derivative drops out under suitable regularity~function=compute marginal optimized value
multimarket contact~~information economics~firms encounter each other across several product or geographic markets;interactions may alter competitive incentives across markets~function=analyze interconnected rivalry
contestable market~~information economics~entry and exit sufficiently unobstructed that incumbent faces potential competition;hit and run entry constrains prices despite concentrated supply~function=explain potential competition discipline
network effect on demand~~information economics~consumer valuation rises with adoption by other users;utility depends on size of compatible participant network~function=analyze interdependent adoption
two sided platform market~~information economics~intermediary connects distinct user groups;participation on each side affects benefits to other side~function=analyze cross group network effects
switching cost lock in~~information economics~customer incurs cost when changing providers or systems;current adoption influences future supplier choice~function=explain persistence through change costs
experience good~~information economics~quality learned substantially through consumption;quality difficult to evaluate accurately before purchase~function=classify goods by information timing
credence good~~information economics~consumer cannot readily verify quality even after consumption;expert may possess superior information about necessary service~function=classify goods with persistent information asymmetry
search good~~information economics~relevant quality attributes can be inspected before buying;buyers evaluate product characteristics without consuming item~function=classify goods by pre purchase verifiability
appropriability problem~~information economics~innovator cannot capture entire social benefit of invention;knowledge spillovers reduce private return to research~function=explain underinvestment in innovation
hold up problem~~information economics~relationship specific sunk investment alters bargaining leverage;post investment renegotiation can reduce original expected return~function=explain underinvestment from renegotiation risk
"""),())
infer=G.infer
