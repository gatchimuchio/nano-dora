# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: market structure strategy."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r35h_market_structure_strategy",concept_rows("""
contestable market theory~~industrial organization and market strategy~entry and exit are relatively costless;threat of entrant disciplines incumbent behavior~function=describe competition through potential entry
limit pricing~~industrial organization and market strategy~incumbent sets price below short run monopoly optimum;low price discourages potential entry~function=describe strategic use of price to deter entry
predatory pricing economic model~~industrial organization and market strategy~temporary below-cost pricing sacrifices current profit;later market power would permit recoupment~function=analyze hypothetical exclusion incentives
raising rivals costs~~industrial organization and market strategy~strategic action increases competitor operating expenses;relative competitiveness shifts toward incumbent~function=describe cost-based exclusion mechanism
essential facilities concept~~industrial organization and market strategy~an input is difficult to replicate;downstream activity depends on access to facility~function=describe bottleneck market dependence
vertical foreclosure~~industrial organization and market strategy~upstream or downstream incumbent restricts access;rival firms face impaired distribution or input channels~function=analyze exclusion across production stages
vertical restraints~~industrial organization and market strategy~contractual restrictions link firms at different supply stages;terms affect pricing or distribution decisions~function=describe coordination between successive markets
exclusive dealing~~industrial organization and market strategy~buyer agrees to source from designated supplier;alternative suppliers face reduced purchasing access~function=identify exclusive purchasing relationship
resale price maintenance~~industrial organization and market strategy~supplier sets conditions on downstream resale price;retailer pricing freedom becomes constrained~function=describe vertical resale pricing arrangement
double marginalization~~industrial organization and market strategy~separate firms sequentially exercise market power;each markup raises downstream final price~function=explain inefficiency of multiple monopoly margins
successive monopolies~~industrial organization and market strategy~different supply-chain levels have market power;pricing decisions involve separate profit maxima~function=model market power across vertical stages
two sided network market~~industrial organization and market strategy~platform connects distinct participant groups;participation value depends on other side's scale~function=describe cross-group platform effects
single homing~~industrial organization and market strategy~participants attach to just one platform;platform rivalry targets exclusive users~function=describe exclusive platform participation
competitive bottleneck~~industrial organization and market strategy~one side single homes while other side multihomes;platform controls access to its unique single-home users~function=analyze asymmetric platform power
tipping point network effects~~industrial organization and market strategy~participation gains amplify further adoption;one network can become dominant after threshold~function=explain self-reinforcing platform concentration
switching cost market power~~industrial organization and market strategy~changing provider incurs monetary or learning burden;existing customers become less responsive to alternatives~function=explain retention through switching frictions
lock in effect~~industrial organization and market strategy~prior adoption creates dependency on compatible assets;switching requires loss of accumulated benefits~function=describe path-dependent vendor attachment
product line stretching~~industrial organization and market strategy~brand extends beyond its prior price or quality segment;extension changes market coverage across tiers~function=describe vertical assortment expansion
horizontal product differentiation~~industrial organization and market strategy~products differ in tastes or attributes;consumers rank variants differently at similar quality~function=explain competition through preference diversity
vertical product differentiation~~industrial organization and market strategy~consumers generally agree on quality ranking;willingness to pay differs across buyers~function=explain quality-tier competition
versioning strategy~~industrial organization and market strategy~producer offers different versions of similar good;customers self-select versions by valuation~function=implement indirect market segmentation
freemium pricing~~industrial organization and market strategy~basic access is provided without charge;premium functions require payment~function=describe tiered adoption and monetization
razor and blades pricing~~industrial organization and market strategy~initial durable is relatively inexpensive;compatible repeat consumables generate later revenue~function=describe complementary-goods monetization
"""),entity_rows("""

"""))
infer=G.infer
