# SPDX-License-Identifier: Apache-2.0
"""Mineral compositions and discriminating crystal or geological attributes."""
from mmlu_r30s_common import make_graph
G=make_graph("mineral_silicate_identities_r32","""
feldspar orthoclase^orthoclase^alkali feldspar|mineral^composition KAlSi3O8;typically monoclinic potassium feldspar^characteristic=composition KAlSi3O8;characteristic=typically monoclinic potassium feldspar
microcline^^alkali feldspar|mineral^composition KAlSi3O8;triclinic potassium feldspar^characteristic=composition KAlSi3O8;characteristic=triclinic potassium feldspar
sanidine^^alkali feldspar|mineral^composition KAlSi3O8;high temperature monoclinic potassium feldspar^characteristic=composition KAlSi3O8;characteristic=high temperature monoclinic potassium feldspar
albite^^plagioclase feldspar|mineral^composition NaAlSi3O8;sodium rich plagioclase end member^characteristic=composition NaAlSi3O8;characteristic=sodium rich plagioclase end member
anorthite^^plagioclase feldspar|mineral^composition CaAl2Si2O8;calcium rich plagioclase end member^characteristic=composition CaAl2Si2O8;characteristic=calcium rich plagioclase end member
forsterite^^olivine mineral|mineral^composition Mg2SiO4;magnesium rich olivine end member^characteristic=composition Mg2SiO4;characteristic=magnesium rich olivine end member
fayalite^^olivine mineral|mineral^composition Fe2SiO4;iron rich olivine end member^characteristic=composition Fe2SiO4;characteristic=iron rich olivine end member
enstatite^^orthopyroxene|mineral^composition MgSiO3;magnesium rich single chain mineral^characteristic=composition MgSiO3;characteristic=magnesium rich single chain mineral
ferrosilite^^orthopyroxene|mineral^composition FeSiO3;iron rich single chain mineral^characteristic=composition FeSiO3;characteristic=iron rich single chain mineral
diopside^^clinopyroxene|mineral^composition CaMgSi2O6;calcium magnesium pyroxene^characteristic=composition CaMgSi2O6;characteristic=calcium magnesium pyroxene
hedenbergite^^clinopyroxene|mineral^composition CaFeSi2O6;calcium iron pyroxene^characteristic=composition CaFeSi2O6;characteristic=calcium iron pyroxene
jadeite^^clinopyroxene|mineral^composition NaAlSi2O6;sodium aluminium pyroxene^characteristic=composition NaAlSi2O6;characteristic=sodium aluminium pyroxene
aegirine^^clinopyroxene|mineral^composition NaFeSi2O6;sodium ferric pyroxene^characteristic=composition NaFeSi2O6;characteristic=sodium ferric pyroxene
wollastonite^^chain silicate|mineral^composition CaSiO3;calcium pyroxenoid^characteristic=composition CaSiO3;characteristic=calcium pyroxenoid
tremolite^^amphibole|mineral^composition Ca2Mg5Si8O22(OH)2;magnesium rich calcium amphibole^characteristic=composition Ca2Mg5Si8O22(OH)2;characteristic=magnesium rich calcium amphibole
actinolite^^amphibole|mineral^composition Ca2(Mg,Fe)5Si8O22(OH)2;calcium magnesium iron amphibole^characteristic=composition Ca2(Mg,Fe)5Si8O22(OH)2;characteristic=calcium magnesium iron amphibole
glaucophane^^amphibole|mineral^composition Na2Mg3Al2Si8O22(OH)2;sodic blue amphibole^characteristic=composition Na2Mg3Al2Si8O22(OH)2;characteristic=sodic blue amphibole
muscovite^^mica|mineral^composition KAl2(AlSi3O10)(OH)2;dioctahedral potassium mica^characteristic=composition KAl2(AlSi3O10)(OH)2;characteristic=dioctahedral potassium mica
phlogopite^^mica|mineral^composition KMg3(AlSi3O10)(OH)2;magnesium rich trioctahedral mica^characteristic=composition KMg3(AlSi3O10)(OH)2;characteristic=magnesium rich trioctahedral mica
talc^^sheet silicate|mineral^composition Mg3Si4O10(OH)2;Mohs hardness one^characteristic=composition Mg3Si4O10(OH)2;characteristic=Mohs hardness one
kaolinite^^clay mineral|mineral^composition Al2Si2O5(OH)4;one to one aluminium silicate layers^characteristic=composition Al2Si2O5(OH)4;characteristic=one to one aluminium silicate layers
pyrophyllite^^sheet silicate|mineral^composition Al2Si4O10(OH)2;dioctahedral aluminium sheet silicate^characteristic=composition Al2Si4O10(OH)2;characteristic=dioctahedral aluminium sheet silicate
serpentine mineral^^sheet silicate|mineral^composition Mg3Si2O5(OH)4;magnesium rich one to one layer composition^characteristic=composition Mg3Si2O5(OH)4;characteristic=magnesium rich one to one layer composition
chrysotile^^serpentine mineral|mineral^composition Mg3Si2O5(OH)4;fibrous rolled layers^characteristic=composition Mg3Si2O5(OH)4;characteristic=fibrous rolled layers
antigorite^^serpentine mineral|mineral^composition Mg3Si2O5(OH)4;modulated sheet structure^characteristic=composition Mg3Si2O5(OH)4;characteristic=modulated sheet structure
pyrope^^garnet|mineral^composition Mg3Al2Si3O12;magnesium aluminium garnet^characteristic=composition Mg3Al2Si3O12;characteristic=magnesium aluminium garnet
almandine^^garnet|mineral^composition Fe3Al2Si3O12;iron aluminium garnet^characteristic=composition Fe3Al2Si3O12;characteristic=iron aluminium garnet
spessartine^^garnet|mineral^composition Mn3Al2Si3O12;manganese aluminium garnet^characteristic=composition Mn3Al2Si3O12;characteristic=manganese aluminium garnet
grossular^^garnet|mineral^composition Ca3Al2Si3O12;calcium aluminium garnet^characteristic=composition Ca3Al2Si3O12;characteristic=calcium aluminium garnet
andradite^^garnet|mineral^composition Ca3Fe2Si3O12;calcium ferric garnet^characteristic=composition Ca3Fe2Si3O12;characteristic=calcium ferric garnet
uvarovite^^garnet|mineral^composition Ca3Cr2Si3O12;calcium chromium garnet^characteristic=composition Ca3Cr2Si3O12;characteristic=calcium chromium garnet
kyanite^^aluminium silicate polymorph|mineral^composition Al2SiO5;characteristic high pressure polymorph^characteristic=composition Al2SiO5;characteristic=characteristic high pressure polymorph
andalusite^^aluminium silicate polymorph|mineral^composition Al2SiO5;characteristic low pressure polymorph^characteristic=composition Al2SiO5;characteristic=characteristic low pressure polymorph
sillimanite^^aluminium silicate polymorph|mineral^composition Al2SiO5;characteristic high temperature polymorph^characteristic=composition Al2SiO5;characteristic=characteristic high temperature polymorph
zircon^^nesosilicate|mineral^composition ZrSiO4;zirconium bearing accessory mineral^characteristic=composition ZrSiO4;characteristic=zirconium bearing accessory mineral
topaz^^nesosilicate|mineral^composition Al2SiO4(F,OH)2;Mohs hardness eight^characteristic=composition Al2SiO4(F,OH)2;characteristic=Mohs hardness eight
staurolite^^nesosilicate|mineral^composition (Fe,Mg)2Al9Si4O23(OH);often displays cruciform twins^characteristic=composition (Fe,Mg)2Al9Si4O23(OH);characteristic=often displays cruciform twins
cordierite^^ring silicate|mineral^composition (Mg,Fe)2Al4Si5O18;magnesium iron aluminium ring silicate^characteristic=composition (Mg,Fe)2Al4Si5O18;characteristic=magnesium iron aluminium ring silicate
beryl^^ring silicate|mineral^composition Be3Al2Si6O18;emerald is chromium or vanadium colored variety^characteristic=composition Be3Al2Si6O18;characteristic=emerald is chromium or vanadium colored variety
tourmaline group^^ring silicate|mineral^composition complex borosilicate;boron bearing mineral group with trigonal symmetry^characteristic=composition complex borosilicate;characteristic=boron bearing mineral group with trigonal symmetry
nepheline^^feldspathoid|mineral^composition (Na,K)AlSiO4;alkali aluminosilicate in silica undersaturated rocks^characteristic=composition (Na,K)AlSiO4;characteristic=alkali aluminosilicate in silica undersaturated rocks
leucite^^feldspathoid|mineral^composition KAlSi2O6;potassium rich feldspathoid^characteristic=composition KAlSi2O6;characteristic=potassium rich feldspathoid
sodalite^^feldspathoid|mineral^composition Na8(Al6Si6O24)Cl2;chloride bearing aluminosilicate^characteristic=composition Na8(Al6Si6O24)Cl2;characteristic=chloride bearing aluminosilicate
analcime^^zeolite mineral|mineral^composition NaAlSi2O6.H2O;hydrated sodium framework aluminosilicate^characteristic=composition NaAlSi2O6.H2O;characteristic=hydrated sodium framework aluminosilicate
""")
infer=G.infer
