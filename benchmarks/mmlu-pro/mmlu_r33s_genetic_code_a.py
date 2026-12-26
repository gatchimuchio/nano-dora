# SPDX-License-Identifier: Apache-2.0
"""Standard genetic code triplets with explicit amino acid or termination interpretation."""
from mmlu_r30s_common import make_graph
G=make_graph("genetic_code_a_r33","""
AUU codon^^RNA triplet^RNA sequence AUU;standard genetic code meaning isoleucine^characteristic=RNA sequence AUU;function=standard genetic code meaning isoleucine
AUC codon^^RNA triplet^RNA sequence AUC;standard genetic code meaning isoleucine^characteristic=RNA sequence AUC;function=standard genetic code meaning isoleucine
AUA codon^^RNA triplet^RNA sequence AUA;standard genetic code meaning isoleucine^characteristic=RNA sequence AUA;function=standard genetic code meaning isoleucine
AUG codon^^RNA triplet^RNA sequence AUG;standard genetic code meaning methionine^characteristic=RNA sequence AUG;function=standard genetic code meaning methionine
ACU codon^^RNA triplet^RNA sequence ACU;standard genetic code meaning threonine^characteristic=RNA sequence ACU;function=standard genetic code meaning threonine
ACC codon^^RNA triplet^RNA sequence ACC;standard genetic code meaning threonine^characteristic=RNA sequence ACC;function=standard genetic code meaning threonine
ACA codon^^RNA triplet^RNA sequence ACA;standard genetic code meaning threonine^characteristic=RNA sequence ACA;function=standard genetic code meaning threonine
ACG codon^^RNA triplet^RNA sequence ACG;standard genetic code meaning threonine^characteristic=RNA sequence ACG;function=standard genetic code meaning threonine
AAU codon^^RNA triplet^RNA sequence AAU;standard genetic code meaning asparagine^characteristic=RNA sequence AAU;function=standard genetic code meaning asparagine
AAC codon^^RNA triplet^RNA sequence AAC;standard genetic code meaning asparagine^characteristic=RNA sequence AAC;function=standard genetic code meaning asparagine
AAA codon^^RNA triplet^RNA sequence AAA;standard genetic code meaning lysine^characteristic=RNA sequence AAA;function=standard genetic code meaning lysine
AAG codon^^RNA triplet^RNA sequence AAG;standard genetic code meaning lysine^characteristic=RNA sequence AAG;function=standard genetic code meaning lysine
AGU codon^^RNA triplet^RNA sequence AGU;standard genetic code meaning serine^characteristic=RNA sequence AGU;function=standard genetic code meaning serine
AGC codon^^RNA triplet^RNA sequence AGC;standard genetic code meaning serine^characteristic=RNA sequence AGC;function=standard genetic code meaning serine
AGA codon^^RNA triplet^RNA sequence AGA;standard genetic code meaning arginine^characteristic=RNA sequence AGA;function=standard genetic code meaning arginine
AGG codon^^RNA triplet^RNA sequence AGG;standard genetic code meaning arginine^characteristic=RNA sequence AGG;function=standard genetic code meaning arginine
""")
infer=G.infer
