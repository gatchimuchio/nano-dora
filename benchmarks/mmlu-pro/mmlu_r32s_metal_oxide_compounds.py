# SPDX-License-Identifier: Apache-2.0
"""Chemical formula identity and independent structural characterization."""
from mmlu_r30s_common import make_graph
G=make_graph("metal_oxide_compounds_r32","""
magnesium oxide^^metal oxide|chemical compound^formula MgO;periclase composition^characteristic=formula MgO;characteristic=periclase composition
calcium oxide^^metal oxide|chemical compound^formula CaO;quicklime^characteristic=formula CaO;characteristic=quicklime
aluminium oxide^alumina^metal oxide|chemical compound^formula Al2O3;corundum composition^characteristic=formula Al2O3;characteristic=corundum composition
titanium dioxide^^metal oxide|chemical compound^formula TiO2;rutile and anatase composition^characteristic=formula TiO2;characteristic=rutile and anatase composition
zinc oxide^^metal oxide|chemical compound^formula ZnO;zincite composition^characteristic=formula ZnO;characteristic=zincite composition
copper i oxide^^metal oxide|chemical compound^formula Cu2O;cuprite composition^characteristic=formula Cu2O;characteristic=cuprite composition
copper ii oxide^^metal oxide|chemical compound^formula CuO;tenorite composition^characteristic=formula CuO;characteristic=tenorite composition
iron ii oxide^^metal oxide|chemical compound^formula FeO;wustite ideal composition^characteristic=formula FeO;characteristic=wustite ideal composition
iron iii oxide^^metal oxide|chemical compound^formula Fe2O3;hematite composition^characteristic=formula Fe2O3;characteristic=hematite composition
iron ii iii oxide^^mixed valence metal oxide|chemical compound^formula Fe3O4;magnetite composition^characteristic=formula Fe3O4;characteristic=magnetite composition
manganese dioxide^^metal oxide|chemical compound^formula MnO2;pyrolusite composition^characteristic=formula MnO2;characteristic=pyrolusite composition
chromium iii oxide^^metal oxide|chemical compound^formula Cr2O3;eskolaite composition^characteristic=formula Cr2O3;characteristic=eskolaite composition
cobalt ii oxide^^metal oxide|chemical compound^formula CoO;divalent cobalt oxide^characteristic=formula CoO;characteristic=divalent cobalt oxide
nickel ii oxide^^metal oxide|chemical compound^formula NiO;bunsenite composition^characteristic=formula NiO;characteristic=bunsenite composition
tin ii oxide^^metal oxide|chemical compound^formula SnO;stannous oxide composition^characteristic=formula SnO;characteristic=stannous oxide composition
tin iv oxide^^metal oxide|chemical compound^formula SnO2;cassiterite composition^characteristic=formula SnO2;characteristic=cassiterite composition
lead ii oxide^^metal oxide|chemical compound^formula PbO;litharge composition^characteristic=formula PbO;characteristic=litharge composition
lead iv oxide^^metal oxide|chemical compound^formula PbO2;plattnerite composition^characteristic=formula PbO2;characteristic=plattnerite composition
vanadium v oxide^^metal oxide|chemical compound^formula V2O5;pentavalent vanadium oxide^characteristic=formula V2O5;characteristic=pentavalent vanadium oxide
molybdenum vi oxide^^metal oxide|chemical compound^formula MoO3;molybdite composition^characteristic=formula MoO3;characteristic=molybdite composition
tungsten vi oxide^^metal oxide|chemical compound^formula WO3;tungstite composition^characteristic=formula WO3;characteristic=tungstite composition
zirconium dioxide^^metal oxide|chemical compound^formula ZrO2;baddeleyite composition^characteristic=formula ZrO2;characteristic=baddeleyite composition
hafnium dioxide^^metal oxide|chemical compound^formula HfO2;hafnium tetravalent oxide^characteristic=formula HfO2;characteristic=hafnium tetravalent oxide
cerium iv oxide^^metal oxide|chemical compound^formula CeO2;ceria composition^characteristic=formula CeO2;characteristic=ceria composition
yttrium oxide^^metal oxide|chemical compound^formula Y2O3;yttria composition^characteristic=formula Y2O3;characteristic=yttria composition
strontium oxide^^metal oxide|chemical compound^formula SrO;strontium and oxide ions in equal ratio^characteristic=formula SrO;characteristic=strontium and oxide ions in equal ratio
barium oxide^^metal oxide|chemical compound^formula BaO;barium and oxide ions in equal ratio^characteristic=formula BaO;characteristic=barium and oxide ions in equal ratio
sulfur dioxide^^nonmetal oxide|chemical compound^formula SO2;bent oxygen sulfur oxygen molecule^characteristic=formula SO2;characteristic=bent oxygen sulfur oxygen molecule
sulfur trioxide^^nonmetal oxide|chemical compound^formula SO3;trigonal planar monomeric sulfur oxide^characteristic=formula SO3;characteristic=trigonal planar monomeric sulfur oxide
nitrous oxide^^nonmetal oxide|chemical compound^formula N2O;linear molecule with nitrogen nitrogen oxygen arrangement^characteristic=formula N2O;characteristic=linear molecule with nitrogen nitrogen oxygen arrangement
nitric oxide^^nonmetal oxide|chemical compound^formula NO;diatomic nitrogen oxygen radical^characteristic=formula NO;characteristic=diatomic nitrogen oxygen radical
nitrogen dioxide^^nonmetal oxide|chemical compound^formula NO2;bent nitrogen oxide radical^characteristic=formula NO2;characteristic=bent nitrogen oxide radical
dinitrogen tetroxide^^nonmetal oxide|chemical compound^formula N2O4;dimer of nitrogen dioxide^characteristic=formula N2O4;characteristic=dimer of nitrogen dioxide
dinitrogen pentoxide^^nonmetal oxide|chemical compound^formula N2O5;acid anhydride of nitric acid^characteristic=formula N2O5;characteristic=acid anhydride of nitric acid
""")
infer=G.infer
