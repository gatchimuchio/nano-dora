# SPDX-License-Identifier: Apache-2.0
"""Standard genetic code triplets with explicit amino acid or termination interpretation."""
from mmlu_r30s_common import make_graph
G=make_graph("genetic_code_u_r33","""
UUU codon^^RNA triplet^RNA sequence UUU;standard genetic code meaning phenylalanine^characteristic=RNA sequence UUU;function=standard genetic code meaning phenylalanine
UUC codon^^RNA triplet^RNA sequence UUC;standard genetic code meaning phenylalanine^characteristic=RNA sequence UUC;function=standard genetic code meaning phenylalanine
UUA codon^^RNA triplet^RNA sequence UUA;standard genetic code meaning leucine^characteristic=RNA sequence UUA;function=standard genetic code meaning leucine
UUG codon^^RNA triplet^RNA sequence UUG;standard genetic code meaning leucine^characteristic=RNA sequence UUG;function=standard genetic code meaning leucine
UCU codon^^RNA triplet^RNA sequence UCU;standard genetic code meaning serine^characteristic=RNA sequence UCU;function=standard genetic code meaning serine
UCC codon^^RNA triplet^RNA sequence UCC;standard genetic code meaning serine^characteristic=RNA sequence UCC;function=standard genetic code meaning serine
UCA codon^^RNA triplet^RNA sequence UCA;standard genetic code meaning serine^characteristic=RNA sequence UCA;function=standard genetic code meaning serine
UCG codon^^RNA triplet^RNA sequence UCG;standard genetic code meaning serine^characteristic=RNA sequence UCG;function=standard genetic code meaning serine
UAU codon^^RNA triplet^RNA sequence UAU;standard genetic code meaning tyrosine^characteristic=RNA sequence UAU;function=standard genetic code meaning tyrosine
UAC codon^^RNA triplet^RNA sequence UAC;standard genetic code meaning tyrosine^characteristic=RNA sequence UAC;function=standard genetic code meaning tyrosine
UAA codon^^RNA triplet^RNA sequence UAA;standard genetic code meaning termination^characteristic=RNA sequence UAA;function=standard genetic code meaning termination
UAG codon^^RNA triplet^RNA sequence UAG;standard genetic code meaning termination^characteristic=RNA sequence UAG;function=standard genetic code meaning termination
UGU codon^^RNA triplet^RNA sequence UGU;standard genetic code meaning cysteine^characteristic=RNA sequence UGU;function=standard genetic code meaning cysteine
UGC codon^^RNA triplet^RNA sequence UGC;standard genetic code meaning cysteine^characteristic=RNA sequence UGC;function=standard genetic code meaning cysteine
UGA codon^^RNA triplet^RNA sequence UGA;standard genetic code meaning termination^characteristic=RNA sequence UGA;function=standard genetic code meaning termination
UGG codon^^RNA triplet^RNA sequence UGG;standard genetic code meaning tryptophan^characteristic=RNA sequence UGG;function=standard genetic code meaning tryptophan
""")
infer=G.infer
