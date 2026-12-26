# SPDX-License-Identifier: Apache-2.0
"""Independent typed human/social domain facts: development demographic fiscal."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r37h_development_demographic_fiscal",concept_rows("""
replacement migration~~development economics and public finance~net migration offsets population loss or labor force shrinkage;required flows depend on demographic scenario assumptions~function=compare migration responses to population change
child quantity quality tradeoff~~development economics and public finance~households allocate resources between number of children and investment per child;rising resource costs change fertility and schooling choices~function=model household fertility investment decisions
human capital externality~~development economics and public finance~individual schooling influences productivity of other people;social returns differ from private earnings gains~function=identify spillovers from education
skill biased technical change~~development economics and public finance~new technology complements some higher skilled labor inputs;relative wages respond to technology driven labor demand~function=explain skill premium change
capital deepening~~development economics and public finance~capital per worker rises over time;labor productivity changes through additional physical capital~function=decompose per worker output growth
total factor productivity residual~~development economics and public finance~output growth unexplained by measured factor input growth;captures efficiency technology and measurement effects~function=decompose aggregate growth
dual economy Lewis model~~development economics and public finance~surplus labor transfers from traditional sector to modern sector;modern expansion eventually raises labor opportunity cost~function=analyze structural development
urban bias hypothesis~~development economics and public finance~policy favors urban sectors relative to agricultural producers;resource allocation may disadvantage rural investment~function=analyze spatial distribution of development policies
fiscal capacity~~development economics and public finance~state can extract revenue through administrative institutions;capacity depends on enforcement information and compliance~function=assess ability to finance public services
fiscal drag~~development economics and public finance~nominal income rises while tax thresholds remain fixed;tax burden increases even without higher statutory rates~function=identify bracket effects of inflation
"""),entity_rows("""

"""))
infer=G.infer
