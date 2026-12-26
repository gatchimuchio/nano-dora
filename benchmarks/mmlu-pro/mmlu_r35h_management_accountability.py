# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: management accountability."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r35h_management_accountability",concept_rows("""
responsibility accounting~~business management control concepts~costs and results are associated with accountable units;evaluation matches delegated authority~function=link financial control to managerial responsibility
cost center~~business management control concepts~manager is evaluated on controllable expenses;revenue authority is outside defined role~function=monitor unit expenditure efficiency
revenue center~~business management control concepts~manager is accountable for sales proceeds;cost or investment authority is limited~function=evaluate revenue generation
profit center~~business management control concepts~manager influences both revenue and expense;unit operating profit is performance focus~function=evaluate contribution from autonomous business activity
investment center~~business management control concepts~manager directs profitability and invested assets;returns relate to capital employed~function=evaluate resource stewardship
controllability principle~~business management control concepts~performance measures reflect factors manager influences;uncontrollable effects are separated where feasible~function=align accountability with decision authority
goal congruence~~business management control concepts~unit incentives encourage actions beneficial to overall organization;local and system objectives reinforce each other~function=coordinate decentralized decisions
suboptimization~~business management control concepts~local metric improves at expense of overall objective;unit target conflicts with system performance~function=identify destructive local optimization
balanced scorecard~~business management control concepts~financial customer process and learning dimensions are tracked;strategic objectives link nonfinancial drivers to outcomes~function=monitor multidimensional strategy execution
strategy map~~business management control concepts~linked objectives show hypothesized cause relationships;leading capabilities connect to desired outcomes~function=represent pathways of strategic execution
key risk indicator~~business management control concepts~metric signals changing exposure to adverse events;thresholds prompt risk investigation~function=monitor emerging risk
key control indicator~~business management control concepts~metric measures operation of critical control;deterioration signals possible control weakness~function=monitor control effectiveness
management by exception~~business management control concepts~significant departures from standards receive managerial attention;routine outcomes remain delegated~function=focus oversight on material deviations
rolling forecast~~business management control concepts~forecast horizon extends as each period passes;estimates are updated with current information~function=maintain continuously renewed planning view
beyond budgeting~~business management control concepts~adaptive planning replaces rigid annual allocation targets;relative performance and dynamic resource allocation are emphasized~function=describe flexible management planning
activity based budgeting~~business management control concepts~planned activities and drivers determine resource requirements;budget quantities stem from process demand~function=calculate resource plan from expected work
continuous budgeting~~business management control concepts~new period is added when current period completes;future planning window remains fixed length~function=renew budget horizon systematically
participative budgeting~~business management control concepts~affected managers contribute to budget formation;local information informs joint target setting~function=improve information incorporation into budgets
budgetary slack~~business management control concepts~manager deliberately creates easier performance target;estimated resource needs or earnings are biased~function=describe incentive-driven target distortion
transfer pricing internal~~business management control concepts~price is assigned to exchanges between organizational units;unit performance depends on internal transaction value~function=allocate internal exchange value
dual transfer pricing~~business management control concepts~selling and buying units use different internal values;central adjustment reconciles difference~function=support incentive alignment across business units
contingent reward leadership~~business management control concepts~specific rewards depend on preannounced performance;exchange relationship guides effort~function=align incentives with stated performance expectations
diagnostic control system~~business management control concepts~outcomes are measured against target values;deviations prompt corrective management action~function=track strategic variables using feedback
interactive control system~~business management control concepts~senior managers regularly engage with emerging uncertainties;dialogue and learning accompany performance information~function=stimulate strategic adaptation through control
"""),entity_rows("""

"""))
infer=G.infer
