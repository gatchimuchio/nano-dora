# SPDX-License-Identifier: Apache-2.0
"""Typed invertebrate families 1 identities and independently testable evidence."""
from mmlu_r30s_common import make_graph
G=make_graph("invertebrate_families_1_r34","""
Apidae^^invertebrate family^classification as hymenopteran family;includes honeybees and bumblebees^characteristic=classification as hymenopteran family;characteristic=includes honeybees and bumblebees
Megachilidae^^invertebrate family^classification as hymenopteran family;includes leafcutter and mason bees^characteristic=classification as hymenopteran family;characteristic=includes leafcutter and mason bees
Halictidae^^invertebrate family^classification as hymenopteran family;includes sweat bees^characteristic=classification as hymenopteran family;characteristic=includes sweat bees
Andrenidae^^invertebrate family^classification as hymenopteran family;includes mining bees^characteristic=classification as hymenopteran family;characteristic=includes mining bees
Colletidae^^invertebrate family^classification as hymenopteran family;includes plasterer bees^characteristic=classification as hymenopteran family;characteristic=includes plasterer bees
Formicidae^^invertebrate family^classification as hymenopteran family;includes ants^characteristic=classification as hymenopteran family;characteristic=includes ants
Vespidae^^invertebrate family^classification as hymenopteran family;includes paper wasps and hornets^characteristic=classification as hymenopteran family;characteristic=includes paper wasps and hornets
Ichneumonidae^^invertebrate family^classification as hymenopteran family;includes many ichneumon parasitoid wasps^characteristic=classification as hymenopteran family;characteristic=includes many ichneumon parasitoid wasps
Braconidae^^invertebrate family^classification as hymenopteran family;includes braconid parasitoids^characteristic=classification as hymenopteran family;characteristic=includes braconid parasitoids
Tenthredinidae^^invertebrate family^classification as hymenopteran family;includes common sawflies^characteristic=classification as hymenopteran family;characteristic=includes common sawflies
Papilionidae^^invertebrate family^classification as lepidopteran family;includes swallowtail butterflies^characteristic=classification as lepidopteran family;characteristic=includes swallowtail butterflies
Pieridae^^invertebrate family^classification as lepidopteran family;includes whites and sulphurs^characteristic=classification as lepidopteran family;characteristic=includes whites and sulphurs
Nymphalidae^^invertebrate family^classification as lepidopteran family;includes brush footed butterflies^characteristic=classification as lepidopteran family;characteristic=includes brush footed butterflies
Lycaenidae^^invertebrate family^classification as lepidopteran family;includes blues coppers and hairstreaks^characteristic=classification as lepidopteran family;characteristic=includes blues coppers and hairstreaks
Hesperiidae^^invertebrate family^classification as lepidopteran family;includes skippers^characteristic=classification as lepidopteran family;characteristic=includes skippers
Sphingidae^^invertebrate family^classification as lepidopteran family;includes hawkmoths^characteristic=classification as lepidopteran family;characteristic=includes hawkmoths
Saturniidae^^invertebrate family^classification as lepidopteran family;includes giant silk moths^characteristic=classification as lepidopteran family;characteristic=includes giant silk moths
Bombycidae^^invertebrate family^classification as lepidopteran family;includes mulberry silkworm moth^characteristic=classification as lepidopteran family;characteristic=includes mulberry silkworm moth
Geometridae^^invertebrate family^classification as lepidopteran family;includes inchworm moths^characteristic=classification as lepidopteran family;characteristic=includes inchworm moths
Noctuidae^^invertebrate family^classification as lepidopteran family;includes many cutworms and owlet moths^characteristic=classification as lepidopteran family;characteristic=includes many cutworms and owlet moths
Erebidae^^invertebrate family^classification as lepidopteran family;includes tiger and tussock moths^characteristic=classification as lepidopteran family;characteristic=includes tiger and tussock moths
Tortricidae^^invertebrate family^classification as lepidopteran family;includes leafroller moths^characteristic=classification as lepidopteran family;characteristic=includes leafroller moths
Tineidae^^invertebrate family^classification as lepidopteran family;includes clothes moths^characteristic=classification as lepidopteran family;characteristic=includes clothes moths
Crambidae^^invertebrate family^classification as lepidopteran family;includes grass veneer moths^characteristic=classification as lepidopteran family;characteristic=includes grass veneer moths
Pyralidae^^invertebrate family^classification as lepidopteran family;includes snout moths such as meal moth^characteristic=classification as lepidopteran family;characteristic=includes snout moths such as meal moth
Carabidae^^invertebrate family^classification as coleopteran family;includes ground beetles^characteristic=classification as coleopteran family;characteristic=includes ground beetles
Cicindelidae^^invertebrate family^classification as coleopteran family;includes tiger beetles under family rank^characteristic=classification as coleopteran family;characteristic=includes tiger beetles under family rank
Coccinellidae^^invertebrate family^classification as coleopteran family;includes lady beetles^characteristic=classification as coleopteran family;characteristic=includes lady beetles
""")
infer=G.infer
