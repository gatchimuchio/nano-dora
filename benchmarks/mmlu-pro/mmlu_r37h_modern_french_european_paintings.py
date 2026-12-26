# SPDX-License-Identifier: Apache-2.0
"""Independent typed human/social domain facts: modern french european paintings."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r37h_modern_french_european_paintings",concept_rows("""

"""),entity_rows("""
The Gleaners (Millet painting)~~creator=Jean-Francois Millet;genre=painting
The Angelus (Millet painting)~~creator=Jean-Francois Millet;genre=painting
The Sower (Millet painting)~~creator=Jean-Francois Millet;genre=painting
The Balcony (Manet painting)~~creator=Edouard Manet;genre=painting
The Railway (Manet painting)~~creator=Edouard Manet;genre=painting
The Execution of Emperor Maximilian (Manet)~~creator=Edouard Manet;genre=painting
A Bar at the Folies Bergere~~creator=Edouard Manet;genre=painting
The Rue Montorgueil~~creator=Claude Monet;genre=painting
Women in the Garden~~creator=Claude Monet;genre=painting
The Japanese Footbridge (Monet)~~creator=Claude Monet;genre=painting
The Artist's Garden at Giverny~~creator=Claude Monet;genre=painting
Woman with a Parasol Madame Monet and Her Son~~creator=Claude Monet;genre=painting
The Cradle (Morisot painting)~~creator=Berthe Morisot;genre=painting
Summer's Day (Morisot painting)~~creator=Berthe Morisot;genre=painting
The Boating Party (Cassatt painting)~~creator=Mary Cassatt;genre=painting
In the Loge (Cassatt painting)~~creator=Mary Cassatt;genre=painting
"""))
infer=G.infer
