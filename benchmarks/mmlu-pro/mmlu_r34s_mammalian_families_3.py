# SPDX-License-Identifier: Apache-2.0
"""Typed mammalian families 3 identities and independently testable evidence."""
from mmlu_r30s_common import make_graph
G=make_graph("mammalian_families_3_r34","""
Spalacidae^^mammal family^classification as rodent family;includes blind mole rats^characteristic=classification as rodent family;characteristic=includes blind mole rats
Talpidae^^mammal family^classification as eulipotyphlan family;includes moles and desmans^characteristic=classification as eulipotyphlan family;characteristic=includes moles and desmans
Soricidae^^mammal family^classification as eulipotyphlan family;includes shrews^characteristic=classification as eulipotyphlan family;characteristic=includes shrews
Erinaceidae^^mammal family^classification as eulipotyphlan family;includes hedgehogs and gymnures^characteristic=classification as eulipotyphlan family;characteristic=includes hedgehogs and gymnures
Hominidae^^mammal family^classification as primate family;includes humans orangutans gorillas and chimpanzees^characteristic=classification as primate family;characteristic=includes humans orangutans gorillas and chimpanzees
Hylobatidae^^mammal family^classification as primate family;includes gibbons^characteristic=classification as primate family;characteristic=includes gibbons
Cercopithecidae^^mammal family^classification as primate family;includes macaques and baboons^characteristic=classification as primate family;characteristic=includes macaques and baboons
Atelidae^^mammal family^classification as primate family;includes howler and spider monkeys^characteristic=classification as primate family;characteristic=includes howler and spider monkeys
Cebidae^^mammal family^classification as primate family;includes capuchins and squirrel monkeys^characteristic=classification as primate family;characteristic=includes capuchins and squirrel monkeys
Pitheciidae^^mammal family^classification as primate family;includes sakis and uakaris^characteristic=classification as primate family;characteristic=includes sakis and uakaris
Aotidae^^mammal family^classification as primate family;includes night monkeys^characteristic=classification as primate family;characteristic=includes night monkeys
Lemuridae^^mammal family^classification as primate family;includes ring tailed lemurs^characteristic=classification as primate family;characteristic=includes ring tailed lemurs
Indriidae^^mammal family^classification as primate family;includes indri and sifakas^characteristic=classification as primate family;characteristic=includes indri and sifakas
Daubentoniidae^^mammal family^classification as primate family;includes aye aye^characteristic=classification as primate family;characteristic=includes aye aye
Lorisidae^^mammal family^classification as primate family;includes lorises and pottos^characteristic=classification as primate family;characteristic=includes lorises and pottos
Galagidae^^mammal family^classification as primate family;includes bushbabies^characteristic=classification as primate family;characteristic=includes bushbabies
Tarsiidae^^mammal family^classification as primate family;includes tarsiers^characteristic=classification as primate family;characteristic=includes tarsiers
Pteropodidae^^mammal family^classification as chiropteran family;includes flying foxes^characteristic=classification as chiropteran family;characteristic=includes flying foxes
Rhinolophidae^^mammal family^classification as chiropteran family;includes horseshoe bats^characteristic=classification as chiropteran family;characteristic=includes horseshoe bats
Vespertilionidae^^mammal family^classification as chiropteran family;includes evening bats^characteristic=classification as chiropteran family;characteristic=includes evening bats
Molossidae^^mammal family^classification as chiropteran family;includes free tailed bats^characteristic=classification as chiropteran family;characteristic=includes free tailed bats
Phyllostomidae^^mammal family^classification as chiropteran family;includes leaf nosed New World bats^characteristic=classification as chiropteran family;characteristic=includes leaf nosed New World bats
Didelphidae^^mammal family^classification as marsupial family;includes American opossums^characteristic=classification as marsupial family;characteristic=includes American opossums
Macropodidae^^mammal family^classification as marsupial family;includes kangaroos and wallabies^characteristic=classification as marsupial family;characteristic=includes kangaroos and wallabies
Phascolarctidae^^mammal family^classification as marsupial family;includes koala^characteristic=classification as marsupial family;characteristic=includes koala
Vombatidae^^mammal family^classification as marsupial family;includes wombats^characteristic=classification as marsupial family;characteristic=includes wombats
Dasyuridae^^mammal family^classification as marsupial family;includes Tasmanian devil and quolls^characteristic=classification as marsupial family;characteristic=includes Tasmanian devil and quolls
Thylacinidae^^mammal family^classification as marsupial family;includes extinct thylacine^characteristic=classification as marsupial family;characteristic=includes extinct thylacine
Peramelidae^^mammal family^classification as marsupial family;includes bandicoots^characteristic=classification as marsupial family;characteristic=includes bandicoots
Ornithorhynchidae^^mammal family^classification as monotreme family;includes platypus^characteristic=classification as monotreme family;characteristic=includes platypus
Tachyglossidae^^mammal family^classification as monotreme family;includes echidnas^characteristic=classification as monotreme family;characteristic=includes echidnas
""")
infer=G.infer
