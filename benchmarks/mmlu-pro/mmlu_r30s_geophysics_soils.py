# SPDX-License-Identifier: Apache-2.0
"""Earth structure, geomorphology, sedimentary processes and soils."""
from mmlu_r30s_common import make_graph
G=make_graph("geophysics_soils_r30","""
continental crust^^earth layer^relatively thick buoyant crust|low-density crust;typically felsic composition|granitic average composition^characteristic=relatively low density
oceanic crust^^earth layer^relatively thin dense crust|thin ocean-floor crust;basalt and gabbro composition|mafic average composition^characteristic=relatively high density
earth mantle^^earth layer^silicate region between crust and core|layer beneath crust above core;mostly solid rock that deforms over geologic time|solid-state convection^component=silicate minerals
outer core^^earth layer^liquid metallic layer|molten iron-rich alloy;surrounds solid inner core|conducting convecting metal^characteristic=liquid metallic state
inner core^^earth layer^solid metallic center|solid iron-rich alloy;innermost part of earth|very high pressure^characteristic=solid metallic state
lithosphere^^earth mechanical layer^rigid outer shell|rigid mechanical layer;crust and uppermost mantle|includes crust and rigid upper mantle^component=crust;component=rigid upper mantle
asthenosphere^^earth mechanical layer^weak ductile upper mantle region|mechanically weak layer beneath lithosphere;permits plate movement|solid but slowly flowing rock^location=beneath lithosphere
mohorovicic discontinuity^moho^earth boundary^boundary between crust and mantle|crust-mantle interface;increase in seismic velocity|seismic velocity jump^location=between crust and mantle
gutenberg discontinuity^^earth boundary^boundary between mantle and outer core|mantle-core interface;secondary waves cease propagation|major seismic velocity discontinuity^location=between mantle and outer core
seismic surface wave^^seismic wave class^travels along earth surface|propagates near surface;amplitude decreases with depth|energy concentrated near surface^location=near earth surface
rayleigh wave^^seismic wave class^surface wave|traveling near surface;elliptical particle motion|rolling ground motion^characteristic=elliptical particle motion
love wave^^seismic wave class^surface wave|traveling near surface;horizontal transverse particle motion|side-to-side shear motion^characteristic=horizontal transverse motion
seismograph^^geophysical instrument^records ground motion|detects seismic movement;produces time series trace|seismogram record^product=seismogram
moment magnitude scale^^earthquake measure^based on seismic moment|derived from fault area slip and rigidity;logarithmic earthquake size measure|magnitude derived from source physics^characteristic=seismic moment based
modified mercalli intensity^^earthquake measure^observed shaking effects|perceived shaking and damage;varies by location|local intensity scale^characteristic=observed local effects
shield volcano^^volcanic landform^broad gentle slopes|low broad volcanic profile;typically fluid basaltic lavas|low viscosity lava flows^characteristic=broad gentle slopes
stratovolcano^^volcanic landform^steep-sided composite cone|tall steep volcano;alternating lava and fragmental deposits|layers of lava and pyroclasts^component=lava and pyroclastic deposits
caldera^^volcanic landform^large volcanic depression|broad collapse depression;formed by collapse after magma withdrawal|volcanic roof collapse^cause=collapse associated with magma withdrawal
batholith^^intrusive body^very large intrusive igneous mass|large plutonic body;formed below surface|cooled in crust^location=crust
dike geological^^intrusive body^tabular igneous intrusion|sheet-like intrusive body;cuts across preexisting layers|discordant to bedding^characteristic=discordant intrusion
sill geological^^intrusive body^tabular igneous intrusion|sheet-like igneous body;parallel to preexisting strata|concordant with bedding^characteristic=concordant intrusion
talus^^geomorphic deposit^angular rock fragments|coarse broken rock debris;accumulates at base of steep slope|rockfall deposit beneath cliff^location=base of steep slope
alluvial fan^^geomorphic deposit^fan-shaped sediment body|spreading fan deposit;stream exits steep valley onto flatter ground|reduced channel slope at mountain front^cause=decreasing flow competence
river delta^^geomorphic deposit^sediment accumulation at river mouth|deposition where river enters standing water;channel distributaries often form|diverging distributary channels^location=river mouth
meander^^fluvial landform^sinuous river bend|curved channel loop;outer bank erosion and inner bank deposition|lateral migration^characteristic=sinuous channel
oxbow lake^^fluvial landform^cutoff meander loop|abandoned river meander;isolated crescent-shaped water body|disconnected curved channel^cause=meander cutoff
floodplain^^fluvial landform^relatively flat land beside river|low-lying adjacent river land;periodically inundated by overflowing river|overbank flooding^location=beside river channel
moraine^^glacial deposit^unsorted glacial debris|accumulated till;deposited directly by glacier|associated with ice margin^component=glacial till
glacial till^^glacial deposit^unsorted sediment|poorly sorted clasts;deposited directly by glacial ice|direct ice deposition^characteristic=poor sorting
erratic boulder^^glacial deposit^large transported rock|boulder moved far from source;different geology from local bedrock|glacial transport^carrier=glacial ice
cirque^^glacial landform^bowl-shaped hollow|amphitheater-shaped depression;at head of mountain glacier|glacial erosion headwall^location=mountain glacier head
u-shaped valley^^glacial landform^wide trough with steep sides|broad flat-bottomed trough;formed by glacial erosion|glacier scours former valley^cause=glacial erosion
karst landscape^^geomorphic landform^dissolution of soluble rock|weathering of carbonate bedrock;sinkholes and caves|underground drainage^cause=rock dissolution
soil o horizon^^soil horizon^surface layer of organic residues|organic litter layer;dominated by decomposing plant material|high organic matter^component=organic material
soil a horizon^topsoil^soil horizon^mineral soil mixed with organic matter|mineral-organic mixture;near soil surface|upper mineral horizon^location=upper mineral soil
soil e horizon^^soil horizon^zone of eluviation|leached horizon;loss of clay iron or organic matter|often pale-colored layer^characteristic=material removal
soil b horizon^subsoil^soil horizon^below surface horizons|beneath topsoil;often accumulates translocated clay or oxides|zone of alteration and accumulation^location=below surface soil
soil c horizon^^soil horizon^relatively weakly altered parent material|unconsolidated parent material;below developed soil horizons|limited pedogenesis^location=below developed soil horizons
soil texture^^soil property^relative sand silt and clay fractions|proportion of particle size classes;influences water retention|affects hydraulic behavior^characteristic=particle size proportions
soil porosity^^soil property^void volume divided by total volume|fraction of pore space;controls capacity to hold fluid|pore space available for water or air^characteristic=fraction of void volume
soil field capacity^^soil water property^water remaining after free drainage|retained water after gravitational drainage;soil water content at reduced drainage|field drained soil state^characteristic=water retained after free drainage
soil wilting point^^soil water property^water content too low for sustained plant turgor|plants unable to maintain turgor;strongly bound soil water|insufficient extractable water^characteristic=low plant-available water
""")
infer=G.infer
