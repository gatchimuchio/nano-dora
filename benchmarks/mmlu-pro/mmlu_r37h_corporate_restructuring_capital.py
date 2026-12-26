# SPDX-License-Identifier: Apache-2.0
"""Independent typed human/social domain facts: corporate restructuring capital."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r37h_corporate_restructuring_capital",concept_rows("""
trade off theory of capital structure~~corporate finance and restructuring~debt interest tax benefits are weighed against financial distress costs;optimal leverage balances marginal gains and losses~function=explain interior target debt ratio
pecking order theory~~corporate finance and restructuring~firms prefer internal funds before external debt and equity;information asymmetry increases external financing cost~function=explain observed financing hierarchy
debt overhang~~corporate finance and restructuring~existing risky debt captures gains from prospective new investment;equity holders may reject positive total value project~function=identify underinvestment due to senior claims
asset substitution problem~~corporate finance and restructuring~equity holders can prefer riskier asset choices after debt issuance;limited downside increases option like equity payoff~function=analyze risk shifting to creditors
financial covenant~~corporate finance and restructuring~loan agreement imposes conditions on borrower conduct or ratios;violation triggers contractual rights under agreement~function=protect lender from adverse borrower changes
debt maturity structure~~corporate finance and restructuring~financing obligations are distributed over different due dates;rollover risk and liquidity needs affect preferred maturities~function=manage financing refinancing exposure
callable bond~~corporate finance and restructuring~issuer has contractual right to redeem obligations before maturity;value to investor reflects early redemption possibility~function=assess interest rate reinvestment risk
putable bond~~corporate finance and restructuring~bondholder has contractual right to sell obligation back at specified terms;embedded option offers downside protection~function=assess investor redemption flexibility
conversion premium~~corporate finance and restructuring~convertible security price exceeds value of underlying shares obtainable on conversion;compensates for debt characteristics and embedded optionality~function=compare convertible security with equity
tender offer~~corporate finance and restructuring~bidder publicly offers holders specified terms for their securities;acceptance by targeted shareholders transfers ownership~function=execute direct share acquisition process
spin off~~corporate finance and restructuring~parent distributes shares in separated subsidiary to existing owners;independent company emerges without necessarily receiving outside cash~function=separate business unit ownership
carve out~~corporate finance and restructuring~parent sells portion of subsidiary equity to external investors;parent may retain controlling stake after offering~function=raise capital while creating traded subsidiary shares
leveraged buyout~~corporate finance and restructuring~acquisition uses substantial debt financing;target cash flow or assets support repayment obligations~function=finance ownership transfer through leverage
management buyout~~corporate finance and restructuring~existing managers acquire controlling ownership interest;management changes from agent to significant owner~function=align ownership with incumbent leadership
earnout clause~~corporate finance and restructuring~part of acquisition price depends on future performance metrics;payment is contingent on outcomes after closing~function=allocate valuation uncertainty between buyer and seller
share repurchase authorization~~corporate finance and restructuring~corporation permits buying own shares under defined limits;repurchased shares may be retired or held as treasury shares~function=return capital through share acquisition
"""),entity_rows("""

"""))
infer=G.infer
