# SPDX-License-Identifier: Apache-2.0
"""Independent typed human/social domain facts: advanced public finance."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r37h_advanced_public_finance",concept_rows("""
Ramsey taxation rule~~public revenue and fiscal policy~under restrictive assumptions taxed commodities face demand based rates;inelastic compensated demand receives higher rates in simple case~function=allocate tax distortions across commodities
Laffer curve~~public revenue and fiscal policy~tax revenue changes as statutory tax rate varies;higher rate can reduce taxable base sufficiently to lower revenue~function=illustrate nonlinear revenue response
soft budget constraint~~public revenue and fiscal policy~organization expects outside rescue when spending exceeds resources;credible bailout expectation weakens discipline~function=analyze fiscal moral hazard
hard budget constraint~~public revenue and fiscal policy~organization faces credible limit on available resources;losses may force adjustment instead of rescue~function=enforce financial discipline
unfunded mandate~~public revenue and fiscal policy~higher authority requires an activity without sufficient corresponding funds;local body bears implementation expense~function=identify vertical fiscal responsibility mismatch
Ricardian equivalence proposition~~public revenue and fiscal policy~households anticipate future tax liabilities from public debt;under strict assumptions debt repayment expectations offset deficit financed consumption~function=evaluate debt versus tax financing
tax smoothing hypothesis~~public revenue and fiscal policy~government spreads distortionary tax costs across periods;borrowing absorbs temporary expenditure shocks~function=stabilize marginal tax distortion through time
"""),entity_rows("""

"""))
infer=G.infer
