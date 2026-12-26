# SPDX-License-Identifier: Apache-2.0
"""Mineral compositions and discriminating crystal or geological attributes."""
from mmlu_r30s_common import make_graph
G=make_graph("mineral_nonsilicate_identities_r32","""
aragonite^^carbonate mineral|mineral^composition CaCO3;orthorhombic calcium carbonate^characteristic=composition CaCO3;characteristic=orthorhombic calcium carbonate
dolomite^^carbonate mineral|mineral^composition CaMg(CO3)2;calcium magnesium carbonate^characteristic=composition CaMg(CO3)2;characteristic=calcium magnesium carbonate
magnesite^^carbonate mineral|mineral^composition MgCO3;magnesium carbonate mineral^characteristic=composition MgCO3;characteristic=magnesium carbonate mineral
siderite^^carbonate mineral|mineral^composition FeCO3;ferrous iron carbonate^characteristic=composition FeCO3;characteristic=ferrous iron carbonate
rhodochrosite^^carbonate mineral|mineral^composition MnCO3;manganese carbonate mineral^characteristic=composition MnCO3;characteristic=manganese carbonate mineral
smithsonite^^carbonate mineral|mineral^composition ZnCO3;zinc carbonate mineral^characteristic=composition ZnCO3;characteristic=zinc carbonate mineral
cerussite^^carbonate mineral|mineral^composition PbCO3;lead carbonate mineral^characteristic=composition PbCO3;characteristic=lead carbonate mineral
malachite^^carbonate mineral|mineral^composition Cu2CO3(OH)2;green basic copper carbonate^characteristic=composition Cu2CO3(OH)2;characteristic=green basic copper carbonate
azurite^^carbonate mineral|mineral^composition Cu3(CO3)2(OH)2;blue basic copper carbonate^characteristic=composition Cu3(CO3)2(OH)2;characteristic=blue basic copper carbonate
goethite^^oxyhydroxide mineral|mineral^composition FeO(OH);ferric oxyhydroxide in weathered iron deposits^characteristic=composition FeO(OH);characteristic=ferric oxyhydroxide in weathered iron deposits
ilmenite^^oxide mineral|mineral^composition FeTiO3;iron titanium oxide^characteristic=composition FeTiO3;characteristic=iron titanium oxide
rutile^^oxide mineral|mineral^composition TiO2;tetragonal titanium dioxide common in metamorphic rocks^characteristic=composition TiO2;characteristic=tetragonal titanium dioxide common in metamorphic rocks
anatase^^oxide mineral|mineral^composition TiO2;tetragonal polymorph with bipyramidal crystals^characteristic=composition TiO2;characteristic=tetragonal polymorph with bipyramidal crystals
brookite^^oxide mineral|mineral^composition TiO2;orthorhombic titanium dioxide^characteristic=composition TiO2;characteristic=orthorhombic titanium dioxide
corundum^^oxide mineral|mineral^composition Al2O3;Mohs hardness nine^characteristic=composition Al2O3;characteristic=Mohs hardness nine
spinel^^oxide mineral|mineral^composition MgAl2O4;magnesium aluminium cubic oxide^characteristic=composition MgAl2O4;characteristic=magnesium aluminium cubic oxide
chromite^^oxide mineral|mineral^composition FeCr2O4;iron chromium spinel^characteristic=composition FeCr2O4;characteristic=iron chromium spinel
cassiterite^^oxide mineral|mineral^composition SnO2;tin dioxide ore mineral^characteristic=composition SnO2;characteristic=tin dioxide ore mineral
cuprite^^oxide mineral|mineral^composition Cu2O;red cuprous oxide^characteristic=composition Cu2O;characteristic=red cuprous oxide
tenorite^^oxide mineral|mineral^composition CuO;cupric oxide mineral^characteristic=composition CuO;characteristic=cupric oxide mineral
zincite^^oxide mineral|mineral^composition ZnO;zinc oxide mineral^characteristic=composition ZnO;characteristic=zinc oxide mineral
pyrolusite^^oxide mineral|mineral^composition MnO2;manganese dioxide mineral^characteristic=composition MnO2;characteristic=manganese dioxide mineral
pyrite^^sulfide mineral|mineral^composition FeS2;cubic iron disulfide^characteristic=composition FeS2;characteristic=cubic iron disulfide
marcasite^^sulfide mineral|mineral^composition FeS2;orthorhombic iron disulfide^characteristic=composition FeS2;characteristic=orthorhombic iron disulfide
chalcopyrite^^sulfide mineral|mineral^composition CuFeS2;copper iron sulfide^characteristic=composition CuFeS2;characteristic=copper iron sulfide
bornite^^sulfide mineral|mineral^composition Cu5FeS4;copper rich iron sulfide^characteristic=composition Cu5FeS4;characteristic=copper rich iron sulfide
chalcocite^^sulfide mineral|mineral^composition Cu2S;cuprous sulfide mineral^characteristic=composition Cu2S;characteristic=cuprous sulfide mineral
covellite^^sulfide mineral|mineral^composition CuS;indigo blue copper sulfide^characteristic=composition CuS;characteristic=indigo blue copper sulfide
galena^^sulfide mineral|mineral^composition PbS;lead sulfide with cubic cleavage^characteristic=composition PbS;characteristic=lead sulfide with cubic cleavage
sphalerite^^sulfide mineral|mineral^composition ZnS;cubic zinc sulfide^characteristic=composition ZnS;characteristic=cubic zinc sulfide
wurtzite^^sulfide mineral|mineral^composition ZnS;hexagonal zinc sulfide^characteristic=composition ZnS;characteristic=hexagonal zinc sulfide
molybdenite^^sulfide mineral|mineral^composition MoS2;soft layered molybdenum sulfide^characteristic=composition MoS2;characteristic=soft layered molybdenum sulfide
stibnite^^sulfide mineral|mineral^composition Sb2S3;antimony sulfide with elongated crystals^characteristic=composition Sb2S3;characteristic=antimony sulfide with elongated crystals
cinnabar^^sulfide mineral|mineral^composition HgS;red mercury sulfide^characteristic=composition HgS;characteristic=red mercury sulfide
arsenopyrite^^sulfide mineral|mineral^composition FeAsS;iron arsenic sulfide^characteristic=composition FeAsS;characteristic=iron arsenic sulfide
fluorite^^halide mineral|mineral^composition CaF2;Mohs hardness four^characteristic=composition CaF2;characteristic=Mohs hardness four
sylvite^^halide mineral|mineral^composition KCl;potassium chloride mineral^characteristic=composition KCl;characteristic=potassium chloride mineral
anhydrite^^sulfate mineral|mineral^composition CaSO4;water free calcium sulfate^characteristic=composition CaSO4;characteristic=water free calcium sulfate
barite^^sulfate mineral|mineral^composition BaSO4;dense barium sulfate^characteristic=composition BaSO4;characteristic=dense barium sulfate
celestine^^sulfate mineral|mineral^composition SrSO4;strontium sulfate^characteristic=composition SrSO4;characteristic=strontium sulfate
anglesite^^sulfate mineral|mineral^composition PbSO4;lead sulfate mineral^characteristic=composition PbSO4;characteristic=lead sulfate mineral
epsomite^^sulfate mineral|mineral^composition MgSO4.7H2O;magnesium sulfate heptahydrate^characteristic=composition MgSO4.7H2O;characteristic=magnesium sulfate heptahydrate
hydroxyapatite^^phosphate mineral|mineral^composition Ca5(PO4)3OH;hydroxyl bearing apatite end member^characteristic=composition Ca5(PO4)3OH;characteristic=hydroxyl bearing apatite end member
fluorapatite^^phosphate mineral|mineral^composition Ca5(PO4)3F;fluoride bearing apatite end member^characteristic=composition Ca5(PO4)3F;characteristic=fluoride bearing apatite end member
monazite^^phosphate mineral|mineral^composition (Ce,La,Nd,Th)PO4;rare earth rich phosphate^characteristic=composition (Ce,La,Nd,Th)PO4;characteristic=rare earth rich phosphate
xenotime^^phosphate mineral|mineral^composition YPO4;yttrium rich phosphate^characteristic=composition YPO4;characteristic=yttrium rich phosphate
""")
infer=G.infer
