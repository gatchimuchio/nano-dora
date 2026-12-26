# SPDX-License-Identifier: Apache-2.0
"""Typed abstract algebra concept definitions and properties."""
from mmlu_r30s_common import make_graph
G=make_graph("abstract_algebra_morphism_structures_r37", """
algebra kernel of homomorphism^^abstract algebra concept^preimage of identity subgroup under group homomorphism;forms normal subgroup of domain^characteristic=preimage of identity subgroup under group homomorphism;function=forms normal subgroup of domain
algebra image of homomorphism^^abstract algebra concept^set of all mapped elements in codomain;forms subgroup of codomain^characteristic=set of all mapped elements in codomain;function=forms subgroup of codomain
algebra injective group homomorphism^^abstract algebra concept^homomorphism whose kernel consists solely of identity;preserves distinction of distinct source elements^characteristic=homomorphism whose kernel consists solely of identity;function=preserves distinction of distinct source elements
algebra surjective group homomorphism^^abstract algebra concept^homomorphism whose image equals codomain;represents every target group element^characteristic=homomorphism whose image equals codomain;function=represents every target group element
algebra automorphism group^^abstract algebra concept^set of bijective self homomorphisms with composition;describes symmetries of algebraic structure^characteristic=set of bijective self homomorphisms with composition;function=describes symmetries of algebraic structure
algebra inner automorphism^^abstract algebra concept^map sending each group element to conjugation by fixed element;forms normal subgroup of full automorphism group^characteristic=map sending each group element to conjugation by fixed element;function=forms normal subgroup of full automorphism group
algebra characteristic subgroup^^abstract algebra concept^subgroup invariant under all automorphisms of containing group;ensures invariance under intrinsic group symmetries^characteristic=subgroup invariant under all automorphisms of containing group;function=ensures invariance under intrinsic group symmetries
algebra center of group^^abstract algebra concept^elements commuting with every group element;forms characteristic abelian subgroup^characteristic=elements commuting with every group element;function=forms characteristic abelian subgroup
""")
infer=G.infer
