# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: music orchestral stage history."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r36h_music_orchestral_stage_history",concept_rows("""

"""),entity_rows("""
The Flying Dutchman (opera)~~creator=Richard Wagner;genre=opera
Tannhauser (opera)~~creator=Richard Wagner;genre=opera
Lohengrin (opera)~~creator=Richard Wagner;genre=opera
Die Meistersinger von Nurnberg~~creator=Richard Wagner;genre=opera
Parsifal (opera)~~creator=Richard Wagner;genre=music drama
Rienzi (opera)~~creator=Richard Wagner;genre=opera
Die Feen~~creator=Richard Wagner;genre=opera
Das Liebesverbot~~creator=Richard Wagner;genre=opera
Don Carlos (opera)~~creator=Giuseppe Verdi;genre=opera
Macbeth (Verdi opera)~~creator=Giuseppe Verdi;genre=opera
Falstaff (Verdi opera)~~creator=Giuseppe Verdi;genre=opera
Otello (Verdi opera)~~creator=Giuseppe Verdi;genre=opera
Manon Lescaut (Puccini opera)~~creator=Giacomo Puccini;genre=opera
Il trittico~~creator=Giacomo Puccini;genre=opera triptych
Pelleas et Melisande (Debussy opera)~~creator=Claude Debussy;genre=opera
Ariane et Barbe bleue~~creator=Paul Dukas;genre=opera
"""))
infer=G.infer
