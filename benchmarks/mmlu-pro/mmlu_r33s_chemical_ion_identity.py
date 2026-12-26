# SPDX-License-Identifier: Apache-2.0
"""Independent domain-specific classifications, distinguishing observations and typed relations."""
from mmlu_r30s_common import make_graph
G=make_graph("chemical_ion_identity_r33","""
ammonium ion^^chemical ion^classification as polyatomic cation;formula NH4 with positive one charge^characteristic=classification as polyatomic cation;characteristic=formula NH4 with positive one charge
hydronium ion^^chemical ion^classification as polyatomic cation;formula H3O with positive one charge^characteristic=classification as polyatomic cation;characteristic=formula H3O with positive one charge
phosphonium ion^^chemical ion^classification as polyatomic cation;formula PH4 with positive one charge^characteristic=classification as polyatomic cation;characteristic=formula PH4 with positive one charge
hydroxide ion^^chemical ion^classification as polyatomic anion;formula OH with negative one charge^characteristic=classification as polyatomic anion;characteristic=formula OH with negative one charge
carbonate ion^^chemical ion^classification as polyatomic anion;formula CO3 with negative two charge^characteristic=classification as polyatomic anion;characteristic=formula CO3 with negative two charge
hydrogen carbonate ion^bicarbonate ion^chemical ion^classification as polyatomic anion;formula HCO3 with negative one charge^characteristic=classification as polyatomic anion;characteristic=formula HCO3 with negative one charge
nitrate ion^^chemical ion^classification as polyatomic anion;formula NO3 with negative one charge^characteristic=classification as polyatomic anion;characteristic=formula NO3 with negative one charge
nitrite ion^^chemical ion^classification as polyatomic anion;formula NO2 with negative one charge^characteristic=classification as polyatomic anion;characteristic=formula NO2 with negative one charge
sulfate ion^^chemical ion^classification as polyatomic anion;formula SO4 with negative two charge^characteristic=classification as polyatomic anion;characteristic=formula SO4 with negative two charge
hydrogen sulfate ion^bisulfate ion^chemical ion^classification as polyatomic anion;formula HSO4 with negative one charge^characteristic=classification as polyatomic anion;characteristic=formula HSO4 with negative one charge
sulfite ion^^chemical ion^classification as polyatomic anion;formula SO3 with negative two charge^characteristic=classification as polyatomic anion;characteristic=formula SO3 with negative two charge
hydrogen sulfite ion^^chemical ion^classification as polyatomic anion;formula HSO3 with negative one charge^characteristic=classification as polyatomic anion;characteristic=formula HSO3 with negative one charge
thiosulfate ion^^chemical ion^classification as polyatomic anion;formula S2O3 with negative two charge^characteristic=classification as polyatomic anion;characteristic=formula S2O3 with negative two charge
phosphate ion^^chemical ion^classification as polyatomic anion;formula PO4 with negative three charge^characteristic=classification as polyatomic anion;characteristic=formula PO4 with negative three charge
hydrogen phosphate ion^^chemical ion^classification as polyatomic anion;formula HPO4 with negative two charge^characteristic=classification as polyatomic anion;characteristic=formula HPO4 with negative two charge
dihydrogen phosphate ion^^chemical ion^classification as polyatomic anion;formula H2PO4 with negative one charge^characteristic=classification as polyatomic anion;characteristic=formula H2PO4 with negative one charge
perchlorate ion^^chemical ion^classification as polyatomic anion;formula ClO4 with negative one charge^characteristic=classification as polyatomic anion;characteristic=formula ClO4 with negative one charge
chlorate ion^^chemical ion^classification as polyatomic anion;formula ClO3 with negative one charge^characteristic=classification as polyatomic anion;characteristic=formula ClO3 with negative one charge
chlorite ion^^chemical ion^classification as polyatomic anion;formula ClO2 with negative one charge^characteristic=classification as polyatomic anion;characteristic=formula ClO2 with negative one charge
hypochlorite ion^^chemical ion^classification as polyatomic anion;formula ClO with negative one charge^characteristic=classification as polyatomic anion;characteristic=formula ClO with negative one charge
bromate ion^^chemical ion^classification as polyatomic anion;formula BrO3 with negative one charge^characteristic=classification as polyatomic anion;characteristic=formula BrO3 with negative one charge
iodate ion^^chemical ion^classification as polyatomic anion;formula IO3 with negative one charge^characteristic=classification as polyatomic anion;characteristic=formula IO3 with negative one charge
permanganate ion^^chemical ion^classification as polyatomic anion;formula MnO4 with negative one charge^characteristic=classification as polyatomic anion;characteristic=formula MnO4 with negative one charge
manganate ion^^chemical ion^classification as polyatomic anion;formula MnO4 with negative two charge^characteristic=classification as polyatomic anion;characteristic=formula MnO4 with negative two charge
chromate ion^^chemical ion^classification as polyatomic anion;formula CrO4 with negative two charge^characteristic=classification as polyatomic anion;characteristic=formula CrO4 with negative two charge
dichromate ion^^chemical ion^classification as polyatomic anion;formula Cr2O7 with negative two charge^characteristic=classification as polyatomic anion;characteristic=formula Cr2O7 with negative two charge
borate ion^^chemical ion^classification as polyatomic anion;formula BO3 with negative three charge in orthoborate^characteristic=classification as polyatomic anion;characteristic=formula BO3 with negative three charge in orthoborate
tetraborate ion^^chemical ion^classification as polyatomic anion;formula B4O7 with negative two charge^characteristic=classification as polyatomic anion;characteristic=formula B4O7 with negative two charge
metasilicate ion^^chemical ion^classification as polyatomic anion;formula SiO3 with negative two charge^characteristic=classification as polyatomic anion;characteristic=formula SiO3 with negative two charge
orthosilicate ion^^chemical ion^classification as polyatomic anion;formula SiO4 with negative four charge^characteristic=classification as polyatomic anion;characteristic=formula SiO4 with negative four charge
aluminate ion^^chemical ion^classification as polyatomic anion;tetrahydroxoaluminate aqueous species formula AlOH4 with negative one charge^characteristic=classification as polyatomic anion;characteristic=tetrahydroxoaluminate aqueous species formula AlOH4 with negative one charge
oxalate ion^^chemical ion^classification as polyatomic anion;formula C2O4 with negative two charge^characteristic=classification as polyatomic anion;characteristic=formula C2O4 with negative two charge
acetate ion^^chemical ion^classification as polyatomic anion;formula CH3COO with negative one charge^characteristic=classification as polyatomic anion;characteristic=formula CH3COO with negative one charge
formate ion^^chemical ion^classification as polyatomic anion;formula HCOO with negative one charge^characteristic=classification as polyatomic anion;characteristic=formula HCOO with negative one charge
citrate ion^^chemical ion^classification as polyatomic anion;fully deprotonated citric acid formula C6H5O7 with negative three charge^characteristic=classification as polyatomic anion;characteristic=fully deprotonated citric acid formula C6H5O7 with negative three charge
lactate ion^^chemical ion^classification as polyatomic anion;deprotonated lactic acid formula C3H5O3 with negative one charge^characteristic=classification as polyatomic anion;characteristic=deprotonated lactic acid formula C3H5O3 with negative one charge
benzoate ion^^chemical ion^classification as polyatomic anion;formula C6H5COO with negative one charge^characteristic=classification as polyatomic anion;characteristic=formula C6H5COO with negative one charge
peroxide ion^^chemical ion^classification as polyatomic anion;formula O2 with negative two charge^characteristic=classification as polyatomic anion;characteristic=formula O2 with negative two charge
superoxide ion^^chemical ion^classification as polyatomic anion;formula O2 with negative one charge^characteristic=classification as polyatomic anion;characteristic=formula O2 with negative one charge
thiocyanate ion^^chemical ion^classification as polyatomic anion;formula SCN with negative one charge^characteristic=classification as polyatomic anion;characteristic=formula SCN with negative one charge
cyanate ion^^chemical ion^classification as polyatomic anion;formula OCN with negative one charge^characteristic=classification as polyatomic anion;characteristic=formula OCN with negative one charge
azide ion^^chemical ion^classification as polyatomic anion;formula N3 with negative one charge^characteristic=classification as polyatomic anion;characteristic=formula N3 with negative one charge
molybdate ion^^chemical ion^classification as polyatomic anion;formula MoO4 with negative two charge^characteristic=classification as polyatomic anion;characteristic=formula MoO4 with negative two charge
tungstate ion^^chemical ion^classification as polyatomic anion;formula WO4 with negative two charge^characteristic=classification as polyatomic anion;characteristic=formula WO4 with negative two charge
vanadate ion^^chemical ion^classification as polyatomic anion;orthovanadate formula VO4 with negative three charge^characteristic=classification as polyatomic anion;characteristic=orthovanadate formula VO4 with negative three charge
selenate ion^^chemical ion^classification as polyatomic anion;formula SeO4 with negative two charge^characteristic=classification as polyatomic anion;characteristic=formula SeO4 with negative two charge
selenite ion^^chemical ion^classification as polyatomic anion;formula SeO3 with negative two charge^characteristic=classification as polyatomic anion;characteristic=formula SeO3 with negative two charge
arsenate ion^^chemical ion^classification as polyatomic anion;formula AsO4 with negative three charge^characteristic=classification as polyatomic anion;characteristic=formula AsO4 with negative three charge
arsenite ion^^chemical ion^classification as polyatomic anion;fully deprotonated arsenous acid formula AsO3 with negative three charge^characteristic=classification as polyatomic anion;characteristic=fully deprotonated arsenous acid formula AsO3 with negative three charge
sulfide ion^^chemical ion^classification as monatomic anion;formula S with negative two charge^characteristic=classification as monatomic anion;characteristic=formula S with negative two charge
nitride ion^^chemical ion^classification as monatomic anion;formula N with negative three charge^characteristic=classification as monatomic anion;characteristic=formula N with negative three charge
phosphide ion^^chemical ion^classification as monatomic anion;formula P with negative three charge^characteristic=classification as monatomic anion;characteristic=formula P with negative three charge
""")
infer=G.infer
