# SPDX-License-Identifier: Apache-2.0
"""Typed developmental structures 2 identities and independently testable evidence."""
from mmlu_r30s_common import make_graph
G=make_graph("developmental_structures_2_r34","""
paramesonephric duct^^human developmental structure^paired embryonic reproductive duct;forms uterine tubes and uterus^characteristic=paired embryonic reproductive duct;function=forms uterine tubes and uterus
genital tubercle^^human developmental structure^midline external genital prominence;contributes to phallus formation^characteristic=midline external genital prominence;function=contributes to phallus formation
gubernaculum^^human developmental structure^embryonic gonadal attachment;guides gonadal descent^characteristic=embryonic gonadal attachment;function=guides gonadal descent
thyroglossal duct^^human developmental structure^transient thyroid descent tract;connects developing thyroid to tongue base^characteristic=transient thyroid descent tract;function=connects developing thyroid to tongue base
foramen cecum of tongue^^human developmental structure^small dorsal tongue pit;marks origin of thyroid primordium^characteristic=small dorsal tongue pit;function=marks origin of thyroid primordium
Rathke pouch^^human developmental structure^oral ectodermal diverticulum;forms anterior pituitary gland^characteristic=oral ectodermal diverticulum;function=forms anterior pituitary gland
optic vesicle^^human developmental structure^lateral forebrain evagination;forms optic cup^characteristic=lateral forebrain evagination;function=forms optic cup
optic cup^^human developmental structure^bilayered embryonic eye structure;gives rise to neural retina and pigment epithelium^characteristic=bilayered embryonic eye structure;function=gives rise to neural retina and pigment epithelium
lens placode^^human developmental structure^ectodermal thickening over optic vesicle;forms lens vesicle^characteristic=ectodermal thickening over optic vesicle;function=forms lens vesicle
otic placode^^human developmental structure^cranial surface ectodermal thickening;forms otic vesicle^characteristic=cranial surface ectodermal thickening;function=forms otic vesicle
otic vesicle^^human developmental structure^closed ectodermal inner ear structure;gives rise to membranous labyrinth^characteristic=closed ectodermal inner ear structure;function=gives rise to membranous labyrinth
""")
infer=G.infer
