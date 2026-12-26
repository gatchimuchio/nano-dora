# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: philosophy intellectual works."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r36h_philosophy_intellectual_works",concept_rows("""

"""),entity_rows("""
The Search After Truth~~creator=Nicolas Malebranche;genre=philosophical work
Conversations on Metaphysics and Religion~~creator=Nicolas Malebranche;genre=philosophical dialogues
Theodicy (Leibniz work)~~creator=Gottfried Wilhelm Leibniz;genre=philosophical work
Principles of Nature and Grace~~creator=Gottfried Wilhelm Leibniz;genre=philosophical work
Siris (Berkeley work)~~creator=George Berkeley;genre=philosophical work
Idea for a Universal History with a Cosmopolitan Purpose~~creator=Immanuel Kant;genre=philosophical essay
Anthropology from a Pragmatic Point of View~~creator=Immanuel Kant;genre=philosophical work
The Conflict of the Faculties~~creator=Immanuel Kant;genre=philosophical work
Difference Between Fichte's and Schelling's System of Philosophy~~creator=Georg Wilhelm Friedrich Hegel;genre=philosophical work
Philosophy of Nature (Hegel work)~~creator=Georg Wilhelm Friedrich Hegel;genre=philosophical work
The Essence of Christianity~~creator=Ludwig Feuerbach;genre=philosophical work
The Ego and Its Own~~creator=Max Stirner;genre=philosophical work
Daybreak (Nietzsche work)~~creator=Friedrich Nietzsche;genre=philosophical work
"""))
infer=G.infer
