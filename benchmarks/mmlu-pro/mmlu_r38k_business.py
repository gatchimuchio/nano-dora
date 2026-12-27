# SPDX-License-Identifier: Apache-2.0
"""Typed independent business knowledge, not benchmark material."""

from mmlu_r30s_common import make_graph

G = make_graph("r38k_business", """
Taguchi robust design^^business concept^parameter settings chosen to reduce sensitivity to noise factors;quality loss minimized through robustness rather than tolerance tightening alone^function=reduce performance variation from noise factors;characteristic=parameter robustness optimization
Jidoka autonomation^autonomation^business concept^machine or process detects abnormality and halts operation;operator addresses defect cause before production continues^function=prevent propagation of production abnormalities;effect=automatic process interruption on abnormality
Heijunka production leveling^^business concept^production volume and product mix distributed across time;smoothing reduces uneven workload and inventories^function=reduce unevenness in production scheduling;characteristic=leveled volume and mix
kanban replenishment signal^^business concept^consumption of item triggers upstream replenishment request;authorization signal limits work in process^function=operate pull replenishment;characteristic=consumption-triggered release
economic value added^^business concept^net operating profit after tax minus charge for capital employed;capital charge reflects opportunity cost of invested resources^function=measure residual economic profit;component=capital charge
cash conversion cycle^cash-to-cash cycle^business concept^cash tied up between inventory expenditure and customer collection;combines inventory receivables and payables days^function=measure operating working capital timing;component=inventory receivables and payables days
activity based cost driver^^business concept^cost assigned according to activity resource consumption;driver quantity traces activity expense to cost object^function=allocate activity cost to consuming outputs;characteristic=cost causation representation
time driven activity based costing^TDABC^business concept^resource capacity cost rate multiplied by time requirement;practical capacity distinguishes utilized and unused capacity^function=allocate costs using estimated time consumption;component=capacity cost rate
transfer pricing negotiation^^business concept^divisions negotiate internal transaction price;division incentives and group total profit may diverge^function=coordinate decentralized intra-firm exchanges;characteristic=internal bargaining over price
flexible budget variance^^business concept^budget recalculated at actual activity level;difference separates spending performance from activity volume^function=compare cost performance at actual output level;characteristic=activity-adjusted budget comparison
continuous auditing^^business concept^automated analysis evaluates transactions and controls on recurring basis;timely identification of anomalies reduces delay in assurance work^function=provide timely risk and control monitoring;characteristic=automated recurring evaluation
substantive analytical procedure^^business concept^auditor compares recorded amount with independent plausible expectation;significant unexplained deviation prompts additional work^function=obtain substantive evidence by analytical comparison;characteristic=independent expectation development
dual purpose audit test^dual-purpose audit test^business concept^same transaction sample serves tests of controls and substantive verification;separate objectives and evidence evaluated for each purpose^function=obtain two types of audit evidence efficiently;characteristic=combined control and substantive objectives
service profit chain^^business concept^internal service quality influences employee satisfaction and productivity;employee outcomes affect customer loyalty and business results^function=connect employee service processes with commercial outcomes;characteristic=employee-customer-profit causal chain
customer lifetime value decomposition^^business concept^discounted expected contribution from future retained customer relationships;acquisition and servicing costs determine net value^function=appraise long-term customer relationship profitability;component=discounted expected contribution
brand architecture endorsement^^business concept^parent brand visibly supports distinct product brands;subbrands retain identity while gaining parent association^function=organize brand portfolio relationships;characteristic=endorsed distinct brands
blue ocean value innovation^^business concept^strategy seeks simultaneous differentiation and low cost;reconstructs value elements to create less contested demand^function=create new market space;characteristic=value innovation
resource dependence buffering^^business concept^organization reduces exposure to environmental resource uncertainty;alliances reserves and alternative suppliers decrease dependence^function=manage dependence on external actors;characteristic=resource uncertainty mitigation
""")
infer = G.infer
