# SPDX-License-Identifier: Apache-2.0
"""Independent typed Earth, environment and art concepts."""
from mmlu_r30s_common import make_graph

G = make_graph("r39k_other", """
yardang wind erosion^^geological concept^wind abrasion and deflation sculpt elongated bedrock ridges;ridge orientation reflects prevailing erosive winds^cause=wind erosion;characteristic=streamlined elongated ridge
ventifact facet development^^geological concept^windborne abrasive grains polish and shape exposed stone;faceted surfaces reflect persistent abrasion^cause=wind-driven particle abrasion;product=faceted stone
zeugens arid landform^^geological concept^resistant rock cap overlies softer strata;differential wind erosion can form elongated tabular ridges^cause=differential erosion;characteristic=cap-protected rock ridge
barchanoid ridge^^geological concept^crescentic dunes become laterally joined;undulating transverse ridge develops with increased sand supply^characteristic=linked crescentic dune forms;cause=interaction of adjacent dunes
parabolic dune vegetation arms^^geological concept^U-shaped dune extends trailing arms anchored by vegetation;central advancing nose travels downwind^direction=central nose downwind;characteristic=vegetation anchored upwind arms
seif longitudinal dune^^geological concept^long narrow sand ridge aligned broadly with resultant transport;alternating winds can maintain a sharp crest^characteristic=elongated longitudinal dune ridge;cause=bidirectional oblique sand transport
erg sand sea^^geological concept^extensive desert region dominated by accumulated mobile sand;dune fields occupy wide area largely lacking exposed bedrock^characteristic=large dune-covered area;location=arid region
reg desert pavement^^geological concept^arid land surface dominated by coarse gravel or stones;fine material removal and soil processes produce stony armor^characteristic=stone-covered desert surface;function=limit further sediment deflation
inselberg isolated residual hill^^geological concept^resistant rock mass stands abruptly above surrounding low-relief surface;differential weathering and erosion isolate elevated bedrock^characteristic=isolated steep residual elevation;cause=differential erosion
pediment erosional surface^^geological concept^gently sloping bedrock surface extends outward from mountain front;erosion and sediment transport shape lower-gradient surface^location=arid mountain foot;characteristic=gently sloping erosional bedrock
alluvial bajada coalescence^^geological concept^neighboring alluvial fans merge along mountain front;combined sediment apron extends into basin^cause=merging adjacent alluvial fans;location=mountain front
playa ephemeral lake flat^^geological concept^closed dryland basin periodically holds water;evaporation leaves flat fine sediment and possible salts^location=internally drained arid basin;characteristic=intermittent flooding and drying
tafoni cavernous weathering^^geological concept^small to large rounded cavities develop in exposed rock;granular disintegration can create honeycomb weathering patterns^characteristic=cavernous weathering hollows;effect=localized rock cavities
tor residual outcrop^^geological concept^joint-controlled weathering leaves isolated piles or masses of resistant rock;erosion exposes rounded or blocky outcrop^cause=differential weathering and removal;characteristic=isolated rocky outcrop
gilgai microrelief^^geological concept^shrink-swell clay soil produces alternating small mounds and depressions;seasonal volume change shapes irregular ground^cause=clay shrink-swell cycles;characteristic=small mound-depression pattern
scree talus accumulation^^geological concept^angular fragments accumulate at base of steep rock slope;gravity-driven rockfall forms coarse debris apron^cause=rockfall and gravitational transport;location=base of rock slope
solifluction lobe^^geological concept^water-saturated surface soil slowly deforms downslope;periglacial freeze-thaw conditions can produce tongue-shaped deposits^cause=slow saturated soil movement;characteristic=downslope lobate form
palsa peat mound^^geological concept^peat-covered mound contains perennial frozen core;differential ground freezing heaves surface in subarctic wetlands^location=permafrost peatland;component=frozen mound core
thermokarst subsidence^^geological concept^ground ice melts and volume support decreases;irregular depressions or ponds develop on thawing permafrost terrain^cause=thaw of ground ice;effect=land surface subsidence
ice wedge polygon^^geological concept^thermal contraction cracks widen through repeated ice growth;network of cracks forms polygonal ground patterns^cause=repeated thermal contraction and ice filling;characteristic=polygonal patterned ground
""")
