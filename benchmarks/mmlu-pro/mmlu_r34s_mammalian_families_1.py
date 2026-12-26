# SPDX-License-Identifier: Apache-2.0
"""Typed mammalian families 1 identities and independently testable evidence."""
from mmlu_r30s_common import make_graph
G=make_graph("mammalian_families_1_r34","""
Felidae^^mammal family^classification as carnivoran family;includes lions and lynxes^characteristic=classification as carnivoran family;characteristic=includes lions and lynxes
Canidae^^mammal family^classification as carnivoran family;includes wolves and foxes^characteristic=classification as carnivoran family;characteristic=includes wolves and foxes
Ursidae^^mammal family^classification as carnivoran family;includes giant pandas and brown bears^characteristic=classification as carnivoran family;characteristic=includes giant pandas and brown bears
Mustelidae^^mammal family^classification as carnivoran family;includes otters and weasels^characteristic=classification as carnivoran family;characteristic=includes otters and weasels
Mephitidae^^mammal family^classification as carnivoran family;includes skunks and stink badgers^characteristic=classification as carnivoran family;characteristic=includes skunks and stink badgers
Procyonidae^^mammal family^classification as carnivoran family;includes raccoons and coatis^characteristic=classification as carnivoran family;characteristic=includes raccoons and coatis
Viverridae^^mammal family^classification as carnivoran family;includes civets and genets^characteristic=classification as carnivoran family;characteristic=includes civets and genets
Herpestidae^^mammal family^classification as carnivoran family;includes mongooses and meerkats^characteristic=classification as carnivoran family;characteristic=includes mongooses and meerkats
Hyaenidae^^mammal family^classification as carnivoran family;includes hyenas and aardwolves^characteristic=classification as carnivoran family;characteristic=includes hyenas and aardwolves
Eupleridae^^mammal family^classification as carnivoran family;includes fossas and Malagasy mongooses^characteristic=classification as carnivoran family;characteristic=includes fossas and Malagasy mongooses
Nandiniidae^^mammal family^classification as carnivoran family;includes African palm civet^characteristic=classification as carnivoran family;characteristic=includes African palm civet
Ailuridae^^mammal family^classification as carnivoran family;includes red panda^characteristic=classification as carnivoran family;characteristic=includes red panda
Odobenidae^^mammal family^classification as carnivoran family;includes walrus^characteristic=classification as carnivoran family;characteristic=includes walrus
Phocidae^^mammal family^classification as carnivoran family;includes elephant seals and harbor seals^characteristic=classification as carnivoran family;characteristic=includes elephant seals and harbor seals
Otariidae^^mammal family^classification as carnivoran family;includes sea lions and fur seals^characteristic=classification as carnivoran family;characteristic=includes sea lions and fur seals
Equidae^^mammal family^classification as perissodactyl family;includes horses zebras and asses^characteristic=classification as perissodactyl family;characteristic=includes horses zebras and asses
Tapiridae^^mammal family^classification as perissodactyl family;includes tapirs^characteristic=classification as perissodactyl family;characteristic=includes tapirs
Rhinocerotidae^^mammal family^classification as perissodactyl family;includes rhinoceroses^characteristic=classification as perissodactyl family;characteristic=includes rhinoceroses
Bovidae^^mammal family^classification as cetartiodactyl family;includes cattle goats and antelopes^characteristic=classification as cetartiodactyl family;characteristic=includes cattle goats and antelopes
Cervidae^^mammal family^classification as cetartiodactyl family;includes deer moose and reindeer^characteristic=classification as cetartiodactyl family;characteristic=includes deer moose and reindeer
Giraffidae^^mammal family^classification as cetartiodactyl family;includes giraffe and okapi^characteristic=classification as cetartiodactyl family;characteristic=includes giraffe and okapi
Antilocapridae^^mammal family^classification as cetartiodactyl family;includes pronghorn^characteristic=classification as cetartiodactyl family;characteristic=includes pronghorn
Moschidae^^mammal family^classification as cetartiodactyl family;includes musk deer^characteristic=classification as cetartiodactyl family;characteristic=includes musk deer
Tragulidae^^mammal family^classification as cetartiodactyl family;includes chevrotains^characteristic=classification as cetartiodactyl family;characteristic=includes chevrotains
Camelidae^^mammal family^classification as cetartiodactyl family;includes camels and llamas^characteristic=classification as cetartiodactyl family;characteristic=includes camels and llamas
Suidae^^mammal family^classification as cetartiodactyl family;includes pigs and warthogs^characteristic=classification as cetartiodactyl family;characteristic=includes pigs and warthogs
Tayassuidae^^mammal family^classification as cetartiodactyl family;includes peccaries^characteristic=classification as cetartiodactyl family;characteristic=includes peccaries
Hippopotamidae^^mammal family^classification as cetartiodactyl family;includes hippopotamuses^characteristic=classification as cetartiodactyl family;characteristic=includes hippopotamuses
Balaenidae^^mammal family^classification as cetacean family;includes right whales and bowhead whale^characteristic=classification as cetacean family;characteristic=includes right whales and bowhead whale
Balaenopteridae^^mammal family^classification as cetacean family;includes blue whales and humpback whales^characteristic=classification as cetacean family;characteristic=includes blue whales and humpback whales
Delphinidae^^mammal family^classification as cetacean family;includes oceanic dolphins and killer whales^characteristic=classification as cetacean family;characteristic=includes oceanic dolphins and killer whales
Phocoenidae^^mammal family^classification as cetacean family;includes porpoises^characteristic=classification as cetacean family;characteristic=includes porpoises
""")
infer=G.infer
