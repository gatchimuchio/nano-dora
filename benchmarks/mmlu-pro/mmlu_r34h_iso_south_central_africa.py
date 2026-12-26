# SPDX-License-Identifier: Apache-2.0
"""Static subdivisions and typed administrative relationships."""
from mmlu_r34h_iso_support import SubdivisionGraph
from mmlu_knowledge_relations import entity
from mmlu_r34h_iso_data_south_central_africa import ROWS
G=SubdivisionGraph("r34h_iso_south_central_africa",(),tuple(entity(n,a,location=c,domain=t,code=code) for n,a,c,t,code in ROWS))
infer=G.infer
