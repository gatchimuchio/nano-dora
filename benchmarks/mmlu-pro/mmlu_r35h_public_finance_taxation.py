# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: public finance taxation."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r35h_public_finance_taxation",concept_rows("""
benefit taxation principle~~public finance policy mechanisms~tax payments relate to public service benefits;charges track anticipated use or advantage~function=describe beneficiary-oriented financing
ability to pay principle~~public finance policy mechanisms~tax burden relates to economic capacity;greater resources justify larger contributions~function=describe capacity-oriented tax design
horizontal equity taxation~~public finance policy mechanisms~taxpayers in equivalent relevant circumstances face similar treatment;liabilities reflect consistent classification~function=evaluate equal treatment among equals
vertical equity taxation~~public finance policy mechanisms~taxpayers with unequal capacities receive different burdens;higher capacity can imply progressively higher liability~function=evaluate treatment across resource levels
tax expenditure~~public finance policy mechanisms~preferential provision reduces revenue relative to benchmark;subsidy is delivered through tax system~function=identify forgone revenue from targeted relief
tax buoyancy~~public finance policy mechanisms~tax revenue growth includes discretionary policy effects;ratio compares observed revenue growth to income growth~function=measure combined revenue responsiveness
tax elasticity~~public finance policy mechanisms~tax revenue change excludes discretionary policy adjustments;response reflects underlying tax structure~function=measure automatic revenue sensitivity
automatic fiscal stabilizer~~public finance policy mechanisms~tax or transfer payments vary with economic activity;fiscal impact changes without new legislation~function=dampen cyclical fluctuations automatically
cyclically adjusted balance~~public finance policy mechanisms~budget position removes estimated cyclical effects;structural revenue and spending are isolated~function=estimate underlying fiscal stance
primary fiscal balance~~public finance policy mechanisms~government receipts are compared with noninterest expenditure;interest payments are excluded from balance~function=measure budget position before debt service interest
fiscal multiplier~~public finance policy mechanisms~initial public fiscal change affects aggregate output;induced spending modifies total response~function=quantify output change relative to fiscal impulse
fiscal space~~public finance policy mechanisms~government can undertake policy without jeopardizing sustainability;financing room depends on market conditions and institutions~function=assess room for additional fiscal action
fiscal rule~~public finance policy mechanisms~numerical or procedural constraints guide public budgets;longer-term targets restrict discretionary departures~function=anchor fiscal management
golden rule public finances~~public finance policy mechanisms~ordinary expenditures are financed by current resources;borrowing is reserved for specified investment~function=separate capital borrowing from routine spending
rainy day fund~~public finance policy mechanisms~financial reserves build during favorable conditions;withdrawal supports budgets when revenue weakens~function=buffer temporary fiscal shocks
fiscal illusion~~public finance policy mechanisms~taxpayers underestimate costs of public services;financing mechanisms obscure resource burdens~function=explain distorted preferences for expenditure
excess burden of taxation~~public finance policy mechanisms~tax changes distort choices beyond revenue transfer;lost surplus exceeds resources collected~function=measure efficiency cost of distortion
optimal commodity taxation~~public finance policy mechanisms~tax rates balance revenue needs and welfare costs;demand responsiveness informs differentiated burdens~function=seek least-distorting commodity tax structure
pigouvian subsidy~~public finance policy mechanisms~positive external benefits are unpriced;payment rewards activities generating spillovers~function=align private and social benefits
lump sum transfer~~public finance policy mechanisms~payment does not depend on marginal choice or income;incentives at relevant margins remain unchanged~function=redistribute resources without direct marginal distortion
negative income tax~~public finance policy mechanisms~low measured income triggers net transfer;benefit phases out as income rises~function=provide income support through tax schedule
refundable tax credit~~public finance policy mechanisms~credit can exceed calculated tax liability;excess amount is paid to eligible claimant~function=extend relief beyond positive tax obligations
tax bracket creep~~public finance policy mechanisms~nominal income growth moves taxpayers into higher brackets;thresholds fail to adjust fully with price changes~function=describe implicit tax increase from nominal growth
"""),entity_rows("""

"""))
infer=G.infer
