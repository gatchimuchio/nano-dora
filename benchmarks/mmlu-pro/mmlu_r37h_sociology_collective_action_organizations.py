# SPDX-License-Identifier: Apache-2.0
"""Independent typed human/social domain facts: sociology collective action organizations."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r37h_sociology_collective_action_organizations",concept_rows("""
political opportunity structure~~collective action and social movements~institutional openness allies and repression shape mobilization prospects;collective action responds to external political environment~function=explain movement emergence conditions
resource mobilization approach~~collective action and social movements~collective action depends on access to money organization and networks;grievance alone insufficient for movement capacity~function=analyze movement resource organization
frame alignment process~~collective action and social movements~movement interpretations link with potential participants' beliefs and concerns;alignment facilitates recruitment and collective identity~function=explain meaning based mobilization
frame bridging~~collective action and social movements~ideologically compatible but disconnected interpretations connected;movement reaches actors sharing relevant concerns~function=build support across dispersed groups
frame amplification~~collective action and social movements~existing value or belief clarified and strengthened in movement message;emphasis increases motivational salience~function=intensify shared interpretive commitments
frame extension~~collective action and social movements~movement interpretation expands to include interests of additional constituencies;new concerns incorporated beyond original focus~function=broaden movement relevance
frame transformation~~collective action and social movements~established interpretation replaced with qualitatively different understanding;participants reinterpret previously assumed conditions~function=enable radical change in problem meaning
diagnostic framing~~collective action and social movements~collective interpretation identifies problem and assigns responsibility;definition structures understanding of grievance~function=define target of movement concern
prognostic framing~~collective action and social movements~collective interpretation proposes response or strategy;solution linked to diagnosed problem~function=articulate movement action plan
motivational framing~~collective action and social movements~message provides justification and urgency for participation;appeal encourages actors to act collectively~function=encourage mobilization
repertoire of contention~~collective action and social movements~historically available set of collective action forms;forms learned and adapted across episodes~function=describe shared protest practices
movement spillover~~collective action and social movements~ideas tactics or networks carry from one collective movement to another;prior mobilization affects new movement capacity~function=explain cross movement influence
movement abeyance structure~~collective action and social movements~organization preserves networks and identity during unfavorable periods;continuity sustains resources for later mobilization~function=explain movement persistence during quiescence
free rider problem in collective action~~collective action and social movements~individual benefits from collective good without contributing;private incentive undermines group provision~function=explain collective undercontribution
"""),entity_rows("""

"""))
infer=G.infer
