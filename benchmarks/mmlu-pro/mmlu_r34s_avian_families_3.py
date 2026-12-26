# SPDX-License-Identifier: Apache-2.0
"""Typed avian families 3 identities and independently testable evidence."""
from mmlu_r30s_common import make_graph
G=make_graph("avian_families_3_r34","""
Oriolidae^^bird family^classification as passerine family;includes Old World orioles^characteristic=classification as passerine family;characteristic=includes Old World orioles
Paradisaeidae^^bird family^classification as passerine family;includes birds of paradise^characteristic=classification as passerine family;characteristic=includes birds of paradise
Ptilonorhynchidae^^bird family^classification as passerine family;includes bowerbirds^characteristic=classification as passerine family;characteristic=includes bowerbirds
Hirundinidae^^bird family^classification as passerine family;includes swallows and martins^characteristic=classification as passerine family;characteristic=includes swallows and martins
Paridae^^bird family^classification as passerine family;includes tits and chickadees^characteristic=classification as passerine family;characteristic=includes tits and chickadees
Sittidae^^bird family^classification as passerine family;includes nuthatches^characteristic=classification as passerine family;characteristic=includes nuthatches
Certhiidae^^bird family^classification as passerine family;includes treecreepers^characteristic=classification as passerine family;characteristic=includes treecreepers
Troglodytidae^^bird family^classification as passerine family;includes wrens^characteristic=classification as passerine family;characteristic=includes wrens
Mimidae^^bird family^classification as passerine family;includes mockingbirds and thrashers^characteristic=classification as passerine family;characteristic=includes mockingbirds and thrashers
Sturnidae^^bird family^classification as passerine family;includes starlings and mynas^characteristic=classification as passerine family;characteristic=includes starlings and mynas
Turdidae^^bird family^classification as passerine family;includes true thrushes^characteristic=classification as passerine family;characteristic=includes true thrushes
Muscicapidae^^bird family^classification as passerine family;includes Old World flycatchers and chats^characteristic=classification as passerine family;characteristic=includes Old World flycatchers and chats
Bombycillidae^^bird family^classification as passerine family;includes waxwings^characteristic=classification as passerine family;characteristic=includes waxwings
Passeridae^^bird family^classification as passerine family;includes Old World sparrows^characteristic=classification as passerine family;characteristic=includes Old World sparrows
Ploceidae^^bird family^classification as passerine family;includes weaverbirds^characteristic=classification as passerine family;characteristic=includes weaverbirds
Estrildidae^^bird family^classification as passerine family;includes waxbills and estrildid finches^characteristic=classification as passerine family;characteristic=includes waxbills and estrildid finches
Fringillidae^^bird family^classification as passerine family;includes true finches^characteristic=classification as passerine family;characteristic=includes true finches
Icteridae^^bird family^classification as passerine family;includes New World blackbirds and orioles^characteristic=classification as passerine family;characteristic=includes New World blackbirds and orioles
Parulidae^^bird family^classification as passerine family;includes New World warblers^characteristic=classification as passerine family;characteristic=includes New World warblers
Thraupidae^^bird family^classification as passerine family;includes tanagers^characteristic=classification as passerine family;characteristic=includes tanagers
Cardinalidae^^bird family^classification as passerine family;includes cardinals and grosbeaks^characteristic=classification as passerine family;characteristic=includes cardinals and grosbeaks
Alaudidae^^bird family^classification as passerine family;includes larks^characteristic=classification as passerine family;characteristic=includes larks
Motacillidae^^bird family^classification as passerine family;includes wagtails and pipits^characteristic=classification as passerine family;characteristic=includes wagtails and pipits
Laniidae^^bird family^classification as passerine family;includes shrikes^characteristic=classification as passerine family;characteristic=includes shrikes
Vireonidae^^bird family^classification as passerine family;includes vireos^characteristic=classification as passerine family;characteristic=includes vireos
Tyrannidae^^bird family^classification as passerine family;includes tyrant flycatchers^characteristic=classification as passerine family;characteristic=includes tyrant flycatchers
Pipridae^^bird family^classification as passerine family;includes manakins^characteristic=classification as passerine family;characteristic=includes manakins
Cotingidae^^bird family^classification as passerine family;includes cotingas^characteristic=classification as passerine family;characteristic=includes cotingas
Struthionidae^^bird family^classification as palaeognath family;includes ostriches^characteristic=classification as palaeognath family;characteristic=includes ostriches
Rheidae^^bird family^classification as palaeognath family;includes rheas^characteristic=classification as palaeognath family;characteristic=includes rheas
Apterygidae^^bird family^classification as palaeognath family;includes kiwis^characteristic=classification as palaeognath family;characteristic=includes kiwis
Casuariidae^^bird family^classification as palaeognath family;includes emu and cassowaries^characteristic=classification as palaeognath family;characteristic=includes emu and cassowaries
Tinamidae^^bird family^classification as palaeognath family;includes tinamous^characteristic=classification as palaeognath family;characteristic=includes tinamous
""")
infer=G.infer
