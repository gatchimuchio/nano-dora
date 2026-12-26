# SPDX-License-Identifier: Apache-2.0
"""Standard genetic code triplets with explicit amino acid or termination interpretation."""
from mmlu_r30s_common import make_graph
G=make_graph("genetic_code_c_r33","""
CUU codon^^RNA triplet^RNA sequence CUU;standard genetic code meaning leucine^characteristic=RNA sequence CUU;function=standard genetic code meaning leucine
CUC codon^^RNA triplet^RNA sequence CUC;standard genetic code meaning leucine^characteristic=RNA sequence CUC;function=standard genetic code meaning leucine
CUA codon^^RNA triplet^RNA sequence CUA;standard genetic code meaning leucine^characteristic=RNA sequence CUA;function=standard genetic code meaning leucine
CUG codon^^RNA triplet^RNA sequence CUG;standard genetic code meaning leucine^characteristic=RNA sequence CUG;function=standard genetic code meaning leucine
CCU codon^^RNA triplet^RNA sequence CCU;standard genetic code meaning proline^characteristic=RNA sequence CCU;function=standard genetic code meaning proline
CCC codon^^RNA triplet^RNA sequence CCC;standard genetic code meaning proline^characteristic=RNA sequence CCC;function=standard genetic code meaning proline
CCA codon^^RNA triplet^RNA sequence CCA;standard genetic code meaning proline^characteristic=RNA sequence CCA;function=standard genetic code meaning proline
CCG codon^^RNA triplet^RNA sequence CCG;standard genetic code meaning proline^characteristic=RNA sequence CCG;function=standard genetic code meaning proline
CAU codon^^RNA triplet^RNA sequence CAU;standard genetic code meaning histidine^characteristic=RNA sequence CAU;function=standard genetic code meaning histidine
CAC codon^^RNA triplet^RNA sequence CAC;standard genetic code meaning histidine^characteristic=RNA sequence CAC;function=standard genetic code meaning histidine
CAA codon^^RNA triplet^RNA sequence CAA;standard genetic code meaning glutamine^characteristic=RNA sequence CAA;function=standard genetic code meaning glutamine
CAG codon^^RNA triplet^RNA sequence CAG;standard genetic code meaning glutamine^characteristic=RNA sequence CAG;function=standard genetic code meaning glutamine
CGU codon^^RNA triplet^RNA sequence CGU;standard genetic code meaning arginine^characteristic=RNA sequence CGU;function=standard genetic code meaning arginine
CGC codon^^RNA triplet^RNA sequence CGC;standard genetic code meaning arginine^characteristic=RNA sequence CGC;function=standard genetic code meaning arginine
CGA codon^^RNA triplet^RNA sequence CGA;standard genetic code meaning arginine^characteristic=RNA sequence CGA;function=standard genetic code meaning arginine
CGG codon^^RNA triplet^RNA sequence CGG;standard genetic code meaning arginine^characteristic=RNA sequence CGG;function=standard genetic code meaning arginine
""")
infer=G.infer
