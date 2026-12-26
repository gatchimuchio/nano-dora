# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: philosophy works."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r35h_philosophy_works",concept_rows("""

"""),entity_rows("""
Either/Or~~creator=Soren Kierkegaard;genre=philosophy
Dawn (Nietzsche book)~~creator=Friedrich Nietzsche;genre=philosophy
The Poverty of Historicism~~creator=Karl Popper;genre=philosophy of history
The City of the Sun~~creator=Tommaso Campanella;genre=utopian philosophy
The Spirit of the Laws~~creator=Montesquieu;genre=political theory
Persian Letters~~creator=Montesquieu;genre=epistolary fiction
Discourse on the Origin of Inequality~~creator=Jean-Jacques Rousseau;genre=political philosophy
The Fundamental Principles of the Metaphysics of Morals~~creator=Immanuel Kant;genre=moral philosophy
Perpetual Peace (essay)~~creator=Immanuel Kant;genre=political philosophy
Philosophy of Right~~creator=Georg Wilhelm Friedrich Hegel;genre=political philosophy
The German Ideology~~creator=Karl Marx and Friedrich Engels;genre=philosophy
The Eighteenth Brumaire of Louis Bonaparte~~creator=Karl Marx;genre=political analysis
Critique of the Gotha Programme~~creator=Karl Marx;genre=political theory
The Condition of the Working Class in England~~creator=Friedrich Engels;genre=social study
The Passions and the Interests~~creator=Albert O. Hirschman;genre=intellectual history
"""))
infer=G.infer
