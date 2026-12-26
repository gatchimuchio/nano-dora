# SPDX-License-Identifier: Apache-2.0
"""Independent typed human/social domain facts: restoration augustan literary works."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r37h_restoration_augustan_literary_works",concept_rows("""

"""),entity_rows("""
Absalom and Achitophel~~creator=John Dryden;genre=political satire
Mac Flecknoe~~creator=John Dryden;genre=verse satire
All for Love (Dryden play)~~creator=John Dryden;genre=tragedy
Marriage A-la-Mode (Dryden play)~~creator=John Dryden;genre=comedy
The Hind and the Panther~~creator=John Dryden;genre=poem
The Country Wife~~creator=William Wycherley;genre=comedy
The Plain Dealer (Wycherley play)~~creator=William Wycherley;genre=comedy
The Man of Mode~~creator=George Etherege;genre=comedy
The Comical Revenge~~creator=George Etherege;genre=comedy
Love for Love~~creator=William Congreve;genre=comedy
The Double Dealer~~creator=William Congreve;genre=comedy
The Mourning Bride~~creator=William Congreve;genre=tragedy
The Relapse (Vanbrugh play)~~creator=John Vanbrugh;genre=comedy
The Provoked Wife~~creator=John Vanbrugh;genre=comedy
The Beaux Stratagem~~creator=George Farquhar;genre=comedy
The Recruiting Officer~~creator=George Farquhar;genre=comedy
The Rover (Behn play)~~creator=Aphra Behn;genre=comedy
The Lucky Chance~~creator=Aphra Behn;genre=comedy
The Rape of the Lock~~creator=Alexander Pope;genre=mock epic
The Dunciad~~creator=Alexander Pope;genre=verse satire
Epistle to Dr Arbuthnot~~creator=Alexander Pope;genre=poem
An Essay on Criticism~~creator=Alexander Pope;genre=verse essay
"""))
infer=G.infer
