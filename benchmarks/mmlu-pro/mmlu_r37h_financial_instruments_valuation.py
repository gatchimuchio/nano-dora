# SPDX-License-Identifier: Apache-2.0
"""Independent typed human/social domain facts: financial instruments valuation."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r37h_financial_instruments_valuation",concept_rows("""
option intrinsic value~~securities and valuation concepts~exercise value is positive difference under current underlying price;zero applies when immediate exercise lacks positive payoff~function=separate immediate payoff from time premium
option time value~~securities and valuation concepts~premium exceeds current intrinsic value;remaining uncertainty and expiry contribute to premium~function=isolate market value of remaining optionality
calendar spread~~securities and valuation concepts~option positions share underlying and strike but differ in expiry;profit depends on term structure and passage of time~function=describe intertemporal derivative exposure
vertical spread~~securities and valuation concepts~long and short options share expiration with different strikes;bounded strike structure shapes payoff~function=describe strike dependent derivative exposure
diagonal spread~~securities and valuation concepts~option positions differ in strike and expiration;combines calendar and directional sensitivity~function=describe mixed maturity strike option exposure
protective collar~~securities and valuation concepts~long asset combined with downside put and upside short call;upside is exchanged partly for downside protection~function=bound portfolio price exposure
basis risk~~securities and valuation concepts~hedged exposure and hedge instrument prices fail to move identically;imperfect correlation leaves residual risk~function=evaluate effectiveness of cross hedges
convexity adjustment~~securities and valuation concepts~second order price sensitivity supplements linear duration estimate;larger yield changes require curvature correction~function=improve bond value change approximation
macaulay duration~~securities and valuation concepts~cash flow timing weighted by present value shares;result expressed as weighted average years~function=measure bond payment time profile
roll down return~~securities and valuation concepts~bond moves toward shorter maturity along existing yield curve;yield change due to aging influences holding period return~function=decompose carry and curve effects
interest rate cap~~securities and valuation concepts~payments occur when floating reference rate exceeds strike;holder retains benefit from lower rates~function=limit variable rate borrowing cost
interest rate floor~~securities and valuation concepts~payments occur when floating reference rate drops below strike;holder gains protection from falling reference rate~function=limit downside floating rate income
forward rate agreement~~securities and valuation concepts~contract settles rate difference for specified future interest period;notional principal is used in computing settlement~function=lock future borrowing or lending rate
"""),entity_rows("""

"""))
infer=G.infer
