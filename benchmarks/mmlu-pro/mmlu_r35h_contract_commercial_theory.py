# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: contract commercial theory."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r35h_contract_commercial_theory",concept_rows("""
offer termination~~general contract and commercial law concepts~proposal ceases to be open for acceptance;expiration revocation or prescribed event ends power~function=describe closure of contract formation opportunity
counteroffer~~general contract and commercial law concepts~reply proposes materially altered agreement terms;original proposal is not accepted as presented~function=distinguish negotiation from acceptance
conditional acceptance~~general contract and commercial law concepts~agreement is expressed subject to stated condition;formation depends on legal treatment of condition~function=identify qualified assent
invitation to treat~~general contract and commercial law concepts~communication solicits offers from others;speaker does not necessarily commit upon immediate assent~function=distinguish negotiation invitation from operative proposal
option agreement~~general contract and commercial law concepts~separate arrangement preserves opportunity to accept;offeror's ordinary revocation power may be limited~function=preserve future contracting choice
condition precedent contract~~general contract and commercial law concepts~specified event must occur before obligation becomes due;duty awaits satisfaction of condition~function=identify trigger for contractual performance
condition subsequent contract~~general contract and commercial law concepts~specified later event terminates existing obligation;duty is initially operative~function=identify event ending contractual duty
concurrent conditions contract~~general contract and commercial law concepts~reciprocal performances are due together;each party's readiness relates to other's performance~function=coordinate simultaneous obligations
divisible contract~~general contract and commercial law concepts~agreement can be apportioned into corresponding performance units;particular consideration matches discrete portion~function=describe separately performable obligations
entire contract~~general contract and commercial law concepts~performance is treated as integrated whole;division into independent payment units is limited~function=describe unified contractual exchange
adequate assurance performance~~general contract and commercial law concepts~reasonable insecurity prompts request for confirmation;assurance addresses prospective nonperformance concern~function=support certainty of future performance
express warranty~~general contract and commercial law concepts~specific contractual statement concerns promised characteristics;affirmative undertaking forms warranty basis~function=describe explicitly stated contractual assurance
implied warranty~~general contract and commercial law concepts~warranty arises by applicable legal rules;express promise need not be present~function=describe legally supplied contractual assurance
covenant further assurances~~general contract and commercial law concepts~party undertakes additional acts needed to effect agreement;documentation or cooperation may be required later~function=support completion of agreed transaction
waiver contract~~general contract and commercial law concepts~party voluntarily relinquishes recognized right;conduct or statement alters ability to insist on term~function=describe relinquishment of contractual right
estoppel by representation~~general contract and commercial law concepts~representation induces reliance under applicable criteria;inconsistent position may become precluded~function=describe reliance-based consistency constraint
rectification contract~~general contract and commercial law concepts~written instrument fails to reflect qualifying actual agreement;remedy corrects memorialization under applicable law~function=align written instrument with established intention
restitution interest~~general contract and commercial law concepts~benefit conferred is restored or accounted for;remedy concerns unjust retention rather than expected profit~function=identify restoration-based remedial objective
expectation interest~~general contract and commercial law concepts~remedy seeks position if promised performance occurred;valuation concerns lost contractual bargain~function=identify bargain-based remedial objective
reliance interest~~general contract and commercial law concepts~remedy seeks position before detrimental transaction reliance;recoverable expenditures concern reliance rather than bargain gain~function=identify reliance-based remedial objective
efficient breach hypothesis~~general contract and commercial law concepts~economic analysis compares performance cost with compensation;breach may increase aggregate surplus under strong assumptions~function=analyze economic model of contractual remedies
severability clause~~general contract and commercial law concepts~invalid provision may be separated from remaining terms;remainder continues if legally appropriate~function=preserve enforceable parts of agreement
integration clause~~general contract and commercial law concepts~document declares intended completeness of agreement;prior negotiations may be limited in evidentiary role~function=identify final memorialization intent
"""),entity_rows("""

"""))
infer=G.infer
