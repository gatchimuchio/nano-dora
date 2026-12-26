# SPDX-License-Identifier: Apache-2.0
"""Independent domain concept and entity relations; benchmark-blind declarations."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r30h_marketing",concept_rows("""
brand equity~~marketing concept~value attributable to brand name|added value of brand identity;customer awareness and associations|brand loyalty and perceived quality~function=measure value attributable to brand
brand awareness~~marketing concept~recognition or recall|recognizes the brand;potential customer memory|brand name recognition~function=measure familiarity
brand loyalty~~marketing concept~repeat purchase|repeatedly buys same brand;preference persists despite alternatives|commitment to a brand~function=retain brand customers
brand extension~~marketing strategy~existing brand name|established brand;new product category|launch in another category~function=leverage brand into new category
line extension~~marketing strategy~existing product category|same category;new flavors or sizes|new variant of current product~function=expand current product line
co-branding~~marketing strategy~two independent brands|two established brand names;jointly marketed product|shared product offering~function=combine brand associations
private label~~brand type~retailer owns brand|store brand ownership;third party manufactures|sold under retailers brand~function=offer retailer-controlled brand
brand cannibalization~~marketing outcome~new product introduced|new product launch;sales diverted from own existing product|reduces sales of firms existing products~function=identify internal sales displacement
undifferentiated marketing~mass marketing~marketing strategy~one marketing mix|single marketing offer;entire market|ignores segment differences~function=serve entire market with one offering
differentiated marketing~~marketing strategy~several market segments|multiple target segments;separate marketing mix for each|distinct offers by segment~function=serve different segments separately
concentrated marketing~niche marketing~marketing strategy~single narrow segment|one market niche;resources focused on niche|specialized marketing effort~function=serve one specialized segment
behavioral segmentation~~segmentation method~purchase behavior|usage patterns;groups customers by actions|segments by loyalty or benefits sought~function=segment by customer behavior
psychographic segmentation~~segmentation method~lifestyle or personality|values and lifestyle;groups customers|segment consumers~function=segment by lifestyle and values
demographic segmentation~~segmentation method~age or income|gender and occupation;groups customers|segment consumers~function=segment by population attributes
geographic segmentation~~segmentation method~geographic location|region or climate;groups customers|segment consumers~function=segment by location
perceptual map~~marketing tool~customer perceptions|how consumers perceive brands;visual dimensions|two-dimensional plot;relative brand positions|competing brands displayed~function=visualize perceived brand positioning
unique selling proposition~usp~marketing concept~distinct customer benefit|specific unique benefit;competitive alternatives|differentiation from rivals~function=communicate distinctive promise
value proposition~~marketing concept~benefits offered|customer value promise;customer needs|cost relative to benefits~function=state value promised to customers
product life cycle~~marketing model~introduction growth maturity decline|four market stages;sales over time|product sales evolution~function=describe product market stages
market introduction stage~~product life cycle stage~newly launched product|product first enters market;low sales and high promotion|slow initial sales~function=establish initial demand
market growth stage~~product life cycle stage~rapidly rising sales|fast sales growth;new competitors enter|market expands rapidly~function=expand product sales
market maturity stage~~product life cycle stage~sales growth slows|sales plateau;intense competition|saturated market~function=defend market share
market decline stage~~product life cycle stage~sales fall|declining product demand;phase-out or reduced investment|market contraction~function=manage product contraction
convenience product~~consumer product~frequent purchase|bought often;minimal comparison|low purchase effort~function=satisfy routine purchase
shopping product~~consumer product~compares alternatives|comparison of brands;price quality and style|considerable purchase effort~function=serve considered purchases
specialty product~~consumer product~unique brand characteristics|distinctive product;special purchase effort|willing to seek specifically~function=serve strong specific preference
unsought product~~consumer product~consumer unaware or uninterested|consumer does not normally seek;requires awareness or promotion|active selling effort~function=stimulate previously unsought demand
product mix width~~product assortment metric~number of product lines|count of distinct lines;company assortment|firms product mix~function=count distinct product lines
product line depth~~product assortment metric~number of variants|count of individual versions;within one product line|same line~function=count variants within line
intensive distribution~~distribution strategy~as many outlets as possible|maximum retail availability;convenience goods|widespread distribution~function=maximize product availability
selective distribution~~distribution strategy~limited selected intermediaries|selected retail outlets;more than one fewer than all|moderate outlet coverage~function=balance availability and channel control
exclusive distribution~~distribution strategy~single authorized dealer|very few intermediaries;exclusive territory rights|exclusive outlet arrangement~function=restrict channel to authorized sellers
direct distribution~~distribution strategy~producer sells directly to consumer|no intermediary;manufacturer to end customer|own sales channel~function=eliminate separate intermediaries
wholesaling~~distribution activity~buys in large quantities|bulk purchases;sells to retailers|resale to businesses~function=mediate bulk business distribution
push promotion~~marketing strategy~promotional efforts aimed at intermediaries|incentivize distributors;retail channel stocks product|push through distribution channel~function=encourage intermediaries to carry product
pull promotion~~marketing strategy~advertises to final consumers|consumer demand created;customers request product at retailers|retailers respond to demand~function=induce customer demand through channel
personal selling~~promotion method~salesperson interacts with buyer|direct interpersonal communication;tailored sales presentation|individual persuasion~function=communicate through sales representative
sales promotion~~promotion method~short-term incentive|temporary incentive;encourage immediate purchase|stimulate trial or sales~function=stimulate short-term sales
public relations~~promotion method~manage public image|organizational reputation;public communication|stakeholder relationships~function=manage public reputation
earned media~~promotion channel~unpaid independent exposure|unsolicited publicity;third party coverage|news coverage or word of mouth~function=generate externally supplied attention
owned media~~promotion channel~brand-controlled channel|company-owned website;publishing controlled by firm|content under company control~function=communicate through owned channels
paid media~~promotion channel~purchased advertising space|paid placement;external communication platform|media placement fee~function=buy communication exposure
customer relationship management~crm~marketing system~customer information integrated|customer data management;maintain ongoing relationships|personalized customer interactions~function=manage customer relationships
customer lifetime value~clv~marketing metric~expected future customer contribution|future cash flows from customer;entire relationship|retention duration and margins~function=estimate long-term customer economic value
customer acquisition cost~cac~marketing metric~sales and marketing expenditure|customer acquisition expenditure;new customers obtained|divided by acquired customers~function=measure acquisition cost per customer
churn rate~~marketing metric~customers lost|customer cancellations;period beginning customer base|period proportion~function=measure customer attrition
conversion rate~~marketing metric~desired action completed|customers converted;eligible visitors or leads|fraction of audience~function=measure completed target action proportion
cross-selling~~selling technique~existing customer|current buyer;additional related product|complementary offering~function=sell complementary products
upselling~~selling technique~customer considers purchase|current product under consideration;higher-value version|premium upgrade~function=increase product value purchased
customer journey mapping~~marketing tool~customer touchpoints|sequence of interactions;visualizes experience across stages|from awareness to postpurchase~function=map customer experience
service inseparability~~services marketing property~service produced and consumed simultaneously|production and consumption at same time;provider and customer interact|delivery involves customer~function=describe simultaneous service provision
service perishability~~services marketing property~unused service capacity|unsold service time;cannot be stored for later use|lost capacity~function=describe nonstorable service supply
service variability~~services marketing property~quality depends on provider or time|inconsistent service quality;same service varies|heterogeneity of service delivery~function=describe heterogeneous service output
service intangibility~~services marketing property~cannot inspect physically before purchase|lacks tangible form;service experience|nonphysical offering~function=describe nonphysical service
"""),entity_rows("""

"""))
infer=G.infer
