# SPDX-License-Identifier: Apache-2.0
"""Independent typed human/social domain facts: strategic product portfolio."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r37h_strategic_product_portfolio",concept_rows("""
cannibalization rate~~business strategy and product portfolio management~new product sales displace sales of existing product in same firm;percentage measures internal lost demand relative to new purchases~function=evaluate incremental benefit of product launch
product line filling~~business strategy and product portfolio management~firm adds offerings inside existing product line limits;new variant addresses gaps between established offerings~function=increase coverage within product range
umbrella brand strategy~~business strategy and product portfolio management~several products share a common master brand;reputation transfers across individual offerings~function=coordinate identity across product portfolio
endorsed brand architecture~~business strategy and product portfolio management~individual brand maintains distinct name with explicit parent endorsement;association communicates credibility while preserving differentiation~function=link independent offerings to organizational reputation
fighter brand~~business strategy and product portfolio management~lower priced offering defends established premium brand against cheaper competition;separate positioning limits dilution of premium perception~function=protect high margin market segment
brand extension dilution~~business strategy and product portfolio management~new category association weakens established parent brand meaning;consumer views of core offerings may deteriorate~function=evaluate reputation risk from category expansion
co branding partnership~~business strategy and product portfolio management~two established brands jointly identify a product or campaign;each contributes associations to combined offering~function=combine complementary brand equity
private label strategy~~business strategy and product portfolio management~retailer sells products under retailer controlled brand;manufacturer identity may remain secondary to retail brand~function=differentiate assortment and capture retail margin
category captain arrangement~~business strategy and product portfolio management~retailer delegates some category management analysis to selected supplier;supplier advises assortment or shelf plans subject to oversight~function=coordinate retail category performance
penetration pricing strategy~~business strategy and product portfolio management~low initial market price encourages rapid adoption;firm seeks volume growth or installed base expansion~function=accelerate entry into price sensitive market
skimming pricing strategy~~business strategy and product portfolio management~high initial launch price targets customers with high willingness to pay;price may decrease as broader segments enter~function=capture early adoption surplus
price fence~~business strategy and product portfolio management~eligibility condition separates consumers offered differing prices;condition reduces arbitrage between segments~function=implement segmented price discrimination
razor and blades model~~business strategy and product portfolio management~primary durable item supports repeat sale of consumables;business profits depend strongly on recurring complementary purchases~function=monetize installed user base
freemium conversion~~business strategy and product portfolio management~basic service is available without charge;some users purchase upgraded functionality or capacity~function=measure movement from free to paid service tier
"""),entity_rows("""

"""))
infer=G.infer
