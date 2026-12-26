# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: auction mechanisms."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r36h_auction_mechanisms",concept_rows("""
all pay auction~~auction and mechanism design concepts~each participant pays its submitted bid;highest bid receives allocation~function=model competitions with sunk bidding expenditures
first price sealed bid auction~~auction and mechanism design concepts~bids are submitted without observing competitors bids;winner pays its own bid~function=describe private simultaneous bid allocation
second price sealed bid auction~~auction and mechanism design concepts~highest bidder obtains the item;winner pays the second highest bid~function=describe threshold price allocation
ascending clock auction~~auction and mechanism design concepts~auctioneer raises a posted price sequentially;participants drop out as price increases~function=discover demand through increasing prices
descending clock auction~~auction and mechanism design concepts~posted price starts high then falls;first bidder accepting the price obtains the item~function=allocate through sequential falling prices
reserve price auction~~auction and mechanism design concepts~seller specifies minimum acceptable payment;item is retained if no bid meets threshold~function=protect minimum sale valuation
common value auction~~auction and mechanism design concepts~object has one underlying value shared by potential bidders;participants receive different signals about that value~function=model bidding under uncertain common worth
affiliated signals~~auction and mechanism design concepts~high observed signal makes other high signals more likely;joint distribution has positive dependence stronger than simple correlation~function=model related valuation information
independent private value model~~auction and mechanism design concepts~each bidder knows its own valuation;other valuations do not alter own intrinsic value~function=model independent private valuation competition
revenue equivalence theorem~~auction and mechanism design concepts~symmetric risk neutral bidders face identical allocation rule;lowest type receives identical expected surplus~function=compare expected seller receipts under standard assumptions
bid shading~~auction and mechanism design concepts~submitted bid lies below private valuation;winning probability is traded against payment conditional on winning~function=describe strategic bid reduction
winner's curse adjustment~~auction and mechanism design concepts~winning selection implies relatively optimistic estimate;conditional valuation is revised downward from prior point estimate~function=account for selection among uncertain common value signals
combinatorial auction~~auction and mechanism design concepts~bidder values bundles of distinct items;allocation considers package bids rather than single independent lots~function=allocate complementary or substitutable items
ascending proxy auction~~auction and mechanism design concepts~software agent follows bidder specified package preferences;prices rise while compatible allocations are searched~function=coordinate package bidding
vcg externality payment~~auction and mechanism design concepts~agent pays welfare loss imposed on other agents;efficient allocation is chosen from reported valuations~function=align truthful reports with welfare maximization under assumptions
individual rationality constraint~~auction and mechanism design concepts~participation utility exceeds outside option;agent can reject proposed contract~function=ensure voluntary participation
ex post incentive compatibility~~auction and mechanism design concepts~truthful reporting remains optimal after other reports are fixed;agent need not average over unknown competitor types~function=characterize robust truthful reporting
bayesian incentive compatibility~~auction and mechanism design concepts~truthful report maximizes expected payoff conditional on own type;expectation uses beliefs about other types~function=characterize Bayesian truthful reporting
"""),entity_rows("""

"""))
infer=G.infer
