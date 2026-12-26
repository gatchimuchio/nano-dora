# SPDX-License-Identifier: Apache-2.0
"""Independent typed human/social domain facts: sociology stratification mobility."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r37h_sociology_stratification_mobility",concept_rows("""
intergenerational mobility~~social stratification and mobility~social position compared between parents and offspring;change reflects movement across generations~function=measure persistence of social advantage
intragenerational mobility~~social stratification and mobility~individual's social position changes within own lifetime;occupational or economic transitions are tracked longitudinally~function=measure career stage social movement
structural mobility~~social stratification and mobility~change in occupational structure creates mobility regardless of relative opportunity;expansion of some social positions alters available destination counts~function=separate structural change from exchange movement
exchange mobility~~social stratification and mobility~individuals change relative positions while total available positions fixed in model;mobility occurs through reshuffling of status positions~function=measure movement beyond structural expansion
status inconsistency~~social stratification and mobility~person holds high status along one dimension and lower status along another;income education and prestige may diverge~function=identify multidimensional status mismatch
status crystallization~~social stratification and mobility~individual's ranked positions across status dimensions are relatively aligned;higher consistency may shape class identity~function=measure convergence of status dimensions
credential inflation~~social stratification and mobility~qualification requirements rise without proportional change in task demands;expanded credential supply may alter signaling value~function=analyze educational stratification
occupational closure~~social stratification and mobility~group restricts entry to occupation through qualifications or legal barriers;exclusion protects status or rewards of insiders~function=explain control over occupational membership
cumulative disadvantage~~social stratification and mobility~initial adverse condition compounds through linked institutions and life stages;later opportunities constrained by earlier outcomes~function=explain widening inequality over time
cumulative advantage~~social stratification and mobility~initial resource benefit yields further access to valuable opportunities;advantages reinforce themselves over time~function=explain compounding inequality
horizontal segregation~~social stratification and mobility~different groups concentrated in different occupations or sectors;distinction concerns type of work rather than hierarchical level~function=describe lateral labor sorting
vertical segregation~~social stratification and mobility~groups distributed unequally across levels of organizational hierarchy;upper authority positions have different representation~function=describe hierarchical labor sorting
labor market segmentation~~social stratification and mobility~workers divided into sectors with different pay conditions and mobility;institutional barriers impede movement across segments~function=explain durable employment inequalities
"""),entity_rows("""

"""))
infer=G.infer
