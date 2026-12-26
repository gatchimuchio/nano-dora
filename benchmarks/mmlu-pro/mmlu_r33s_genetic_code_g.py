# SPDX-License-Identifier: Apache-2.0
"""Standard genetic code triplets with explicit amino acid or termination interpretation."""
from mmlu_r30s_common import make_graph
G=make_graph("genetic_code_g_r33","""
GUU codon^^RNA triplet^RNA sequence GUU;standard genetic code meaning valine^characteristic=RNA sequence GUU;function=standard genetic code meaning valine
GUC codon^^RNA triplet^RNA sequence GUC;standard genetic code meaning valine^characteristic=RNA sequence GUC;function=standard genetic code meaning valine
GUA codon^^RNA triplet^RNA sequence GUA;standard genetic code meaning valine^characteristic=RNA sequence GUA;function=standard genetic code meaning valine
GUG codon^^RNA triplet^RNA sequence GUG;standard genetic code meaning valine^characteristic=RNA sequence GUG;function=standard genetic code meaning valine
GCU codon^^RNA triplet^RNA sequence GCU;standard genetic code meaning alanine^characteristic=RNA sequence GCU;function=standard genetic code meaning alanine
GCC codon^^RNA triplet^RNA sequence GCC;standard genetic code meaning alanine^characteristic=RNA sequence GCC;function=standard genetic code meaning alanine
GCA codon^^RNA triplet^RNA sequence GCA;standard genetic code meaning alanine^characteristic=RNA sequence GCA;function=standard genetic code meaning alanine
GCG codon^^RNA triplet^RNA sequence GCG;standard genetic code meaning alanine^characteristic=RNA sequence GCG;function=standard genetic code meaning alanine
GAU codon^^RNA triplet^RNA sequence GAU;standard genetic code meaning aspartic acid^characteristic=RNA sequence GAU;function=standard genetic code meaning aspartic acid
GAC codon^^RNA triplet^RNA sequence GAC;standard genetic code meaning aspartic acid^characteristic=RNA sequence GAC;function=standard genetic code meaning aspartic acid
GAA codon^^RNA triplet^RNA sequence GAA;standard genetic code meaning glutamic acid^characteristic=RNA sequence GAA;function=standard genetic code meaning glutamic acid
GAG codon^^RNA triplet^RNA sequence GAG;standard genetic code meaning glutamic acid^characteristic=RNA sequence GAG;function=standard genetic code meaning glutamic acid
GGU codon^^RNA triplet^RNA sequence GGU;standard genetic code meaning glycine^characteristic=RNA sequence GGU;function=standard genetic code meaning glycine
GGC codon^^RNA triplet^RNA sequence GGC;standard genetic code meaning glycine^characteristic=RNA sequence GGC;function=standard genetic code meaning glycine
GGA codon^^RNA triplet^RNA sequence GGA;standard genetic code meaning glycine^characteristic=RNA sequence GGA;function=standard genetic code meaning glycine
GGG codon^^RNA triplet^RNA sequence GGG;standard genetic code meaning glycine^characteristic=RNA sequence GGG;function=standard genetic code meaning glycine
""")
infer=G.infer
