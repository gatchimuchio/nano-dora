# SPDX-License-Identifier: Apache-2.0
"""Chemical formula identity and independent structural characterization."""
from mmlu_r30s_common import make_graph
G=make_graph("common_inorganic_compounds_r32","""
water^^hydrogen oxide|chemical compound^formula H2O;molecule of two hydrogen atoms and one oxygen atom^characteristic=formula H2O;characteristic=molecule of two hydrogen atoms and one oxygen atom
hydrogen peroxide^^peroxide|chemical compound^formula H2O2;oxygen oxygen single bond between hydroxyl groups^characteristic=formula H2O2;characteristic=oxygen oxygen single bond between hydroxyl groups
carbon dioxide^^carbon oxide|chemical compound^formula CO2;linear molecular arrangement of two oxygen atoms around carbon^characteristic=formula CO2;characteristic=linear molecular arrangement of two oxygen atoms around carbon
carbon monoxide^^carbon oxide|chemical compound^formula CO;diatomic molecule of carbon and oxygen^characteristic=formula CO;characteristic=diatomic molecule of carbon and oxygen
silicon dioxide^^silicon oxide|chemical compound^formula SiO2;major mineral component in quartz^characteristic=formula SiO2;characteristic=major mineral component in quartz
sodium chloride^^alkali halide|chemical compound^formula NaCl;salt composed of sodium cations and chloride anions^characteristic=formula NaCl;characteristic=salt composed of sodium cations and chloride anions
potassium chloride^^alkali halide|chemical compound^formula KCl;salt composed of potassium cations and chloride anions^characteristic=formula KCl;characteristic=salt composed of potassium cations and chloride anions
lithium chloride^^alkali halide|chemical compound^formula LiCl;salt composed of lithium cations and chloride anions^characteristic=formula LiCl;characteristic=salt composed of lithium cations and chloride anions
sodium fluoride^^alkali halide|chemical compound^formula NaF;salt composed of sodium cations and fluoride anions^characteristic=formula NaF;characteristic=salt composed of sodium cations and fluoride anions
calcium fluoride^^alkaline earth halide|chemical compound^formula CaF2;mineral formula of fluorite^characteristic=formula CaF2;characteristic=mineral formula of fluorite
magnesium chloride^^alkaline earth halide|chemical compound^formula MgCl2;salt of magnesium and two chloride ions^characteristic=formula MgCl2;characteristic=salt of magnesium and two chloride ions
calcium chloride^^alkaline earth halide|chemical compound^formula CaCl2;salt of calcium and two chloride ions^characteristic=formula CaCl2;characteristic=salt of calcium and two chloride ions
potassium bromide^^alkali halide|chemical compound^formula KBr;salt of potassium and bromide ions^characteristic=formula KBr;characteristic=salt of potassium and bromide ions
potassium iodide^^alkali halide|chemical compound^formula KI;salt of potassium and iodide ions^characteristic=formula KI;characteristic=salt of potassium and iodide ions
silver chloride^^metal halide|chemical compound^formula AgCl;white sparingly soluble silver chloride salt^characteristic=formula AgCl;characteristic=white sparingly soluble silver chloride salt
silver bromide^^metal halide|chemical compound^formula AgBr;light sensitive silver bromide salt^characteristic=formula AgBr;characteristic=light sensitive silver bromide salt
silver iodide^^metal halide|chemical compound^formula AgI;silver halide containing iodide ions^characteristic=formula AgI;characteristic=silver halide containing iodide ions
sodium hydroxide^^alkali hydroxide|chemical compound^formula NaOH;ionic solid of sodium and hydroxide^characteristic=formula NaOH;characteristic=ionic solid of sodium and hydroxide
potassium hydroxide^^alkali hydroxide|chemical compound^formula KOH;ionic solid of potassium and hydroxide^characteristic=formula KOH;characteristic=ionic solid of potassium and hydroxide
calcium hydroxide^^alkaline earth hydroxide|chemical compound^formula Ca(OH)2;slaked lime^characteristic=formula Ca(OH)2;characteristic=slaked lime
magnesium hydroxide^^alkaline earth hydroxide|chemical compound^formula Mg(OH)2;mineral brucite composition^characteristic=formula Mg(OH)2;characteristic=mineral brucite composition
aluminium hydroxide^^metal hydroxide|chemical compound^formula Al(OH)3;amphoteric trivalent aluminium hydroxide^characteristic=formula Al(OH)3;characteristic=amphoteric trivalent aluminium hydroxide
ammonia^^nitrogen hydride|chemical compound^formula NH3;trigonal pyramidal nitrogen with three hydrogen atoms^characteristic=formula NH3;characteristic=trigonal pyramidal nitrogen with three hydrogen atoms
ammonium chloride^^ammonium salt|chemical compound^formula NH4Cl;salt containing ammonium and chloride ions^characteristic=formula NH4Cl;characteristic=salt containing ammonium and chloride ions
sodium carbonate^^carbonate salt|chemical compound^formula Na2CO3;carbonate salt with two sodium ions per formula unit^characteristic=formula Na2CO3;characteristic=carbonate salt with two sodium ions per formula unit
sodium hydrogen carbonate^sodium bicarbonate^hydrogen carbonate salt|chemical compound^formula NaHCO3;baking soda^characteristic=formula NaHCO3;characteristic=baking soda
calcium carbonate^^carbonate salt|chemical compound^formula CaCO3;composition of calcite and aragonite^characteristic=formula CaCO3;characteristic=composition of calcite and aragonite
magnesium carbonate^^carbonate salt|chemical compound^formula MgCO3;composition of magnesite^characteristic=formula MgCO3;characteristic=composition of magnesite
barium sulfate^^sulfate salt|chemical compound^formula BaSO4;composition of barite^characteristic=formula BaSO4;characteristic=composition of barite
calcium sulfate^^sulfate salt|chemical compound^formula CaSO4;anhydrous anhydrite composition^characteristic=formula CaSO4;characteristic=anhydrous anhydrite composition
magnesium sulfate^^sulfate salt|chemical compound^formula MgSO4;magnesium and sulfate ions in one to one ratio^characteristic=formula MgSO4;characteristic=magnesium and sulfate ions in one to one ratio
sodium sulfate^^sulfate salt|chemical compound^formula Na2SO4;two sodium ions per sulfate ion^characteristic=formula Na2SO4;characteristic=two sodium ions per sulfate ion
copper ii sulfate^^sulfate salt|chemical compound^formula CuSO4;divalent copper and sulfate ions in equal ratio^characteristic=formula CuSO4;characteristic=divalent copper and sulfate ions in equal ratio
iron ii sulfate^^sulfate salt|chemical compound^formula FeSO4;ferrous iron paired with sulfate^characteristic=formula FeSO4;characteristic=ferrous iron paired with sulfate
iron iii sulfate^^sulfate salt|chemical compound^formula Fe2(SO4)3;ferric iron paired with sulfate^characteristic=formula Fe2(SO4)3;characteristic=ferric iron paired with sulfate
sodium phosphate^^phosphate salt|chemical compound^formula Na3PO4;three sodium ions per orthophosphate^characteristic=formula Na3PO4;characteristic=three sodium ions per orthophosphate
calcium phosphate^^phosphate salt|chemical compound^formula Ca3(PO4)2;three calcium ions per two orthophosphate ions^characteristic=formula Ca3(PO4)2;characteristic=three calcium ions per two orthophosphate ions
ammonium sulfate^^ammonium salt|chemical compound^formula (NH4)2SO4;two ammonium ions per sulfate^characteristic=formula (NH4)2SO4;characteristic=two ammonium ions per sulfate
sodium acetate^^carboxylate salt|chemical compound^formula CH3COONa;salt of acetic acid and sodium^characteristic=formula CH3COONa;characteristic=salt of acetic acid and sodium
calcium acetate^^carboxylate salt|chemical compound^formula Ca(CH3COO)2;calcium paired with two acetate anions^characteristic=formula Ca(CH3COO)2;characteristic=calcium paired with two acetate anions
""")
infer=G.infer
