# SPDX-License-Identifier: Apache-2.0
"""Independent typed human/social domain facts: art modern movement works."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r37h_art_modern_movement_works",concept_rows("""

"""),entity_rows("""
The Green Stripe~~creator=Henri Matisse;genre=painting
Woman with a Hat (Matisse painting)~~creator=Henri Matisse;genre=painting
The Dessert Harmony in Red~~creator=Henri Matisse;genre=painting
The Open Window Collioure~~creator=Henri Matisse;genre=painting
The Joy of Life (Matisse painting)~~creator=Henri Matisse;genre=painting
The Snail (Matisse collage)~~creator=Henri Matisse;genre=collage
The Portuguese (Braque painting)~~creator=Georges Braque;genre=painting
Houses at L'Estaque (Braque)~~creator=Georges Braque;genre=painting
Violin and Candlestick (Braque)~~creator=Georges Braque;genre=painting
Fruit Dish and Glass (Braque)~~creator=Georges Braque;genre=collage
The Three Musicians~~creator=Pablo Picasso;genre=painting
Portrait of Ambroise Vollard (Picasso)~~creator=Pablo Picasso;genre=painting
Ma Jolie~~creator=Pablo Picasso;genre=painting
The Weeping Woman (Picasso)~~creator=Pablo Picasso;genre=painting
I and the Village~~creator=Marc Chagall;genre=painting
The Fiddler (Chagall painting)~~creator=Marc Chagall;genre=painting
Bride and Groom with Eiffel Tower~~creator=Marc Chagall;genre=painting
The Birthday (Chagall painting)~~creator=Marc Chagall;genre=painting
White Crucifixion~~creator=Marc Chagall;genre=painting
"""))
infer=G.infer
