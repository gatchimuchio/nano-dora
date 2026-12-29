# SPDX-License-Identifier: Apache-2.0
"""Independent typed biology concepts."""
from mmlu_r30s_common import make_graph

G = make_graph("r39k_biology", """
Casparian strip barrier^^plant tissue structure^lignified band in radial and transverse walls of root endodermal cells;interrupts extracellular diffusion into vascular cylinder^location=root endodermis;function=restrict apoplastic passage into stele
exodermal Casparian band^^plant tissue structure^Casparian wall modification in outer cortical cell layer;forms an external root permeability boundary^location=root exodermis;function=regulate radial movement of water and solutes
root pressure exudation^^plant physiological process^accumulation of solutes in xylem draws water osmotically;positive hydrostatic pressure drives sap from cut xylem^cause=osmotic water entry into xylem;effect=positive xylem pressure
root elongation zone^^plant tissue structure^cells distal to differentiation zone increase in length;rapid expansion contributes to primary root growth^location=root elongation region;function=extend primary root
tangential periclinal division^^plant developmental process^cell division plane oriented parallel to organ surface;increases number of tissue layers^direction=parallel to organ surface;effect=increase tissue layer number
radial anticlinal division^^plant developmental process^cell division plane transverse to organ surface;daughter cells remain within the same surface layer^direction=perpendicular to surface;effect=increase cells within a layer
secondary phloem fiber^^plant tissue structure^elongated sclerenchymatous cell originating in vascular cambium derivatives;thick walls contribute mechanical reinforcement^origin=vascular cambium;function=provide mechanical support
tylosis development^^plant developmental process^living xylem parenchyma protrudes through vessel pits;balloonlike growth can occlude vessel lumen^origin=xylem parenchyma;effect=obstruction of vessel lumen
reaction wood formation^^plant developmental process^woody plants generate asymmetric secondary xylem in displaced axes;differential mechanical action helps reorient stem or branch^stimulus=displacement of woody axis;function=modify mechanical orientation
bulliform cell rolling^^plant physiological process^large epidermal cells in some grasses lose turgor during dehydration;leaf blade may fold or roll as water status changes^location=grass leaf epidermis;characteristic=turgor-associated leaf movement
stomatal crypt^^plant tissue structure^stomata recessed below surrounding epidermal surface;local chamber alters boundary-layer environment^location=leaf epidermal recess;characteristic=recessed stomatal arrangement
pulvinus movement organ^pulvinus motor organ^plant tissue structure^swollen jointlike region at petiole or leaflet base;regulated differential turgor controls reversible leaf displacement^location=petiole or leaflet base;function=mediate reversible leaf movement
thigmotropism tendril coiling^^plant physiological process^localized mechanical contact initiates unequal growth of tendril sides;curvature brings structure around support^stimulus=mechanical contact;effect=coiling around support
heterophylly plasticity^^plant developmental process^individual plant develops contrasting leaf morphologies;leaf form shifts with environmental or developmental conditions^characteristic=multiple leaf forms on one plant;effect=variation of leaf morphology
heteroblasty transition^^plant developmental process^sequential shoot development changes leaf traits with age;juvenile and adult organs have distinct morphologies^cause=developmental phase change;characteristic=age-associated differences in shoot organs
myrmecophytic domatium^^plant tissue structure^plant provides a specialized internal cavity;resident ants can use cavity as shelter^function=provide nesting space for associated ants;characteristic=ant-housing plant structure
elaiosome dispersal reward^^plant tissue structure^nutrient-rich appendage associated with seed;ants remove or carry seeds while seeking food reward^function=promote ant-mediated seed dispersal;component=nutrient-rich seed appendage
sporopollenin exine^^plant tissue structure^resistant organic polymer constitutes outer pollen wall;wall protects male gametophyte against environmental stress^location=outer pollen wall;function=contribute pollen wall durability
tapetal degeneration^^plant developmental process^nutritive anther layer degenerates during microspore development;cellular constituents contribute to pollen maturation^location=anther tapetum;function=support pollen development
nucellar embryony^^plant reproductive process^embryos originate from maternal nucellar somatic cells;embryonic development is independent of fertilization of those cells^origin=maternal nucellus;characteristic=adventitious embryogenesis
geitonogamous pollination^^plant reproductive process^pollen moves between distinct flowers of a single genetic individual;pollination is functionally selfing although transfer is between flowers^characteristic=interflower pollen transfer within one individual;direction=flower to another flower on same plant
cleistogamous self-pollination^^plant reproductive process^flowers remain closed during reproductive development;fertilization occurs through self-pollination within closed flowers^location=unopened flowers;characteristic=obligate selfing within closed floral structure
protandrous dichogamy^^plant reproductive process^pollen release or male function precedes female receptivity;temporal separation can reduce within-flower selfing^direction=male phase before female phase;function=separate male and female reproductive timing
protogynous dichogamy^^plant reproductive process^female receptivity precedes pollen release or male function;staggered floral phase can reduce within-flower selfing^direction=female phase before male phase;function=separate reproductive phase timing
""")
