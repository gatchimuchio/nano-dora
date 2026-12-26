# SPDX-License-Identifier: Apache-2.0
"""Typed mammalian families 2 identities and independently testable evidence."""
from mmlu_r30s_common import make_graph
G=make_graph("mammalian_families_2_r34","""
Monodontidae^^mammal family^classification as cetacean family;includes beluga and narwhal^characteristic=classification as cetacean family;characteristic=includes beluga and narwhal
Physeteridae^^mammal family^classification as cetacean family;includes sperm whale^characteristic=classification as cetacean family;characteristic=includes sperm whale
Kogiidae^^mammal family^classification as cetacean family;includes pygmy and dwarf sperm whales^characteristic=classification as cetacean family;characteristic=includes pygmy and dwarf sperm whales
Ziphiidae^^mammal family^classification as cetacean family;includes beaked whales^characteristic=classification as cetacean family;characteristic=includes beaked whales
Elephantidae^^mammal family^classification as proboscidean family;includes African and Asian elephants^characteristic=classification as proboscidean family;characteristic=includes African and Asian elephants
Procaviidae^^mammal family^classification as hyracoid family;includes hyraxes^characteristic=classification as hyracoid family;characteristic=includes hyraxes
Trichechidae^^mammal family^classification as sirenian family;includes manatees^characteristic=classification as sirenian family;characteristic=includes manatees
Dugongidae^^mammal family^classification as sirenian family;includes dugong^characteristic=classification as sirenian family;characteristic=includes dugong
Macroscelididae^^mammal family^classification as macroscelidean family;includes elephant shrews^characteristic=classification as macroscelidean family;characteristic=includes elephant shrews
Orycteropodidae^^mammal family^classification as tubulidentate family;includes aardvark^characteristic=classification as tubulidentate family;characteristic=includes aardvark
Manidae^^mammal family^classification as pholidotan family;includes pangolins^characteristic=classification as pholidotan family;characteristic=includes pangolins
Myrmecophagidae^^mammal family^classification as pilosa family;includes giant anteater and tamanduas^characteristic=classification as pilosa family;characteristic=includes giant anteater and tamanduas
Cyclopedidae^^mammal family^classification as pilosa family;includes silky anteaters^characteristic=classification as pilosa family;characteristic=includes silky anteaters
Bradypodidae^^mammal family^classification as pilosa family;includes three toed sloths^characteristic=classification as pilosa family;characteristic=includes three toed sloths
Choloepodidae^^mammal family^classification as pilosa family;includes two toed sloths^characteristic=classification as pilosa family;characteristic=includes two toed sloths
Dasypodidae^^mammal family^classification as cingulate family;includes long nosed armadillos^characteristic=classification as cingulate family;characteristic=includes long nosed armadillos
Chlamyphoridae^^mammal family^classification as cingulate family;includes fairy armadillos^characteristic=classification as cingulate family;characteristic=includes fairy armadillos
Leporidae^^mammal family^classification as lagomorph family;includes rabbits and hares^characteristic=classification as lagomorph family;characteristic=includes rabbits and hares
Ochotonidae^^mammal family^classification as lagomorph family;includes pikas^characteristic=classification as lagomorph family;characteristic=includes pikas
Sciuridae^^mammal family^classification as rodent family;includes squirrels and marmots^characteristic=classification as rodent family;characteristic=includes squirrels and marmots
Castoridae^^mammal family^classification as rodent family;includes beavers^characteristic=classification as rodent family;characteristic=includes beavers
Muridae^^mammal family^classification as rodent family;includes true mice and true rats^characteristic=classification as rodent family;characteristic=includes true mice and true rats
Cricetidae^^mammal family^classification as rodent family;includes hamsters and voles^characteristic=classification as rodent family;characteristic=includes hamsters and voles
Caviidae^^mammal family^classification as rodent family;includes guinea pigs and capybaras^characteristic=classification as rodent family;characteristic=includes guinea pigs and capybaras
Chinchillidae^^mammal family^classification as rodent family;includes chinchillas and viscachas^characteristic=classification as rodent family;characteristic=includes chinchillas and viscachas
Dasyproctidae^^mammal family^classification as rodent family;includes agoutis and acouchis^characteristic=classification as rodent family;characteristic=includes agoutis and acouchis
Erethizontidae^^mammal family^classification as rodent family;includes New World porcupines^characteristic=classification as rodent family;characteristic=includes New World porcupines
Hystricidae^^mammal family^classification as rodent family;includes Old World porcupines^characteristic=classification as rodent family;characteristic=includes Old World porcupines
Heteromyidae^^mammal family^classification as rodent family;includes kangaroo rats and pocket mice^characteristic=classification as rodent family;characteristic=includes kangaroo rats and pocket mice
Geomyidae^^mammal family^classification as rodent family;includes pocket gophers^characteristic=classification as rodent family;characteristic=includes pocket gophers
Dipodidae^^mammal family^classification as rodent family;includes jerboas^characteristic=classification as rodent family;characteristic=includes jerboas
Gliridae^^mammal family^classification as rodent family;includes dormice^characteristic=classification as rodent family;characteristic=includes dormice
""")
infer=G.infer
