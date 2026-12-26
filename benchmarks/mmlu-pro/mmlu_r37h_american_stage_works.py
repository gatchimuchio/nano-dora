# SPDX-License-Identifier: Apache-2.0
"""Independent typed human/social domain facts: american stage works."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r37h_american_stage_works",concept_rows("""

"""),entity_rows("""
The Hairy Ape~~creator=Eugene O'Neill;genre=play
The Emperor Jones~~creator=Eugene O'Neill;genre=play
Beyond the Horizon (O'Neill play)~~creator=Eugene O'Neill;genre=play
Anna Christie~~creator=Eugene O'Neill;genre=play
The Great God Brown~~creator=Eugene O'Neill;genre=play
Strange Interlude~~creator=Eugene O'Neill;genre=play
Ah Wilderness~~creator=Eugene O'Neill;genre=comedy
A Moon for the Misbegotten~~creator=Eugene O'Neill;genre=play
The Rose Tattoo~~creator=Tennessee Williams;genre=play
Summer and Smoke~~creator=Tennessee Williams;genre=play
Suddenly Last Summer~~creator=Tennessee Williams;genre=play
Orpheus Descending~~creator=Tennessee Williams;genre=play
The Night of the Iguana~~creator=Tennessee Williams;genre=play
Sweet Bird of Youth~~creator=Tennessee Williams;genre=play
A View from the Bridge~~creator=Arthur Miller;genre=play
After the Fall~~creator=Arthur Miller;genre=play
The Price (Miller play)~~creator=Arthur Miller;genre=play
Incident at Vichy~~creator=Arthur Miller;genre=play
A Delicate Balance~~creator=Edward Albee;genre=play
The Zoo Story~~creator=Edward Albee;genre=play
Three Tall Women~~creator=Edward Albee;genre=play
The Sandbox (Albee play)~~creator=Edward Albee;genre=play
The American Dream (Albee play)~~creator=Edward Albee;genre=play
Tiny Alice~~creator=Edward Albee;genre=play
"""))
infer=G.infer
