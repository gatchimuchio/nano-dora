# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: world literary works."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r35h_world_literary_works",concept_rows("""

"""),entity_rows("""
The Plum in the Golden Vase~~genre=Chinese novel
The Scholars (novel)~~creator=Wu Jingzi;genre=satirical novel
Godan~~creator=Premchand;genre=novel
A House for Mr Biswas~~creator=V. S. Naipaul;genre=novel
The Mimic Men~~creator=V. S. Naipaul;genre=novel
The Famished Road~~creator=Ben Okri;genre=novel
The Interpreters~~creator=Wole Soyinka;genre=novel
The Cairo Trilogy~~creator=Naguib Mahfouz;genre=novel trilogy
The Kingdom of This World~~creator=Alejo Carpentier;genre=novel
The Lost Steps~~creator=Alejo Carpentier;genre=novel
Hopscotch (novel)~~creator=Julio Cortazar;genre=novel
The Invention of Morel~~creator=Adolfo Bioy Casares;genre=novel
The Aleph and Other Stories~~creator=Jorge Luis Borges;genre=short story collection
Grande Sertao: Veredas~~creator=Joao Guimaraes Rosa;genre=novel
The Passion According to G.H.~~creator=Clarice Lispector;genre=novel
I the Supreme~~creator=Augusto Roa Bastos;genre=novel
El Senor Presidente~~creator=Miguel Angel Asturias;genre=novel
Men of Maize~~creator=Miguel Angel Asturias;genre=novel
The President's Last Love~~creator=Andrey Kurkov;genre=novel
The Petty Demon~~creator=Fyodor Sologub;genre=novel
The Twelve Chairs~~creator=Ilf and Petrov;genre=satirical novel
Petersburg (novel)~~creator=Andrei Bely;genre=novel
The Foundation Pit~~creator=Andrei Platonov;genre=novella
Chevengur~~creator=Andrei Platonov;genre=novel
The Golovlyov Family~~creator=Mikhail Saltykov-Shchedrin;genre=novel
The Queen of Spades (short story)~~creator=Alexander Pushkin;genre=short story
The Kreutzer Sonata (novella)~~creator=Leo Tolstoy;genre=novella
The Steppe (novella)~~creator=Anton Chekhov;genre=novella
The Duel (novella by Chekhov)~~creator=Anton Chekhov;genre=novella
The Life of Klim Samgin~~creator=Maxim Gorky;genre=novel
Mother (novel by Gorky)~~creator=Maxim Gorky;genre=novel
The Leopard (novel)~~creator=Giuseppe Tomasi di Lampedusa;genre=novel
The Betrothed (Manzoni novel)~~creator=Alessandro Manzoni;genre=historical novel
The Late Mattia Pascal~~creator=Luigi Pirandello;genre=novel
Six Characters in Search of an Author~~creator=Luigi Pirandello;genre=play
Zeno's Conscience~~creator=Italo Svevo;genre=novel
The Garden of the Finzi-Continis~~creator=Giorgio Bassani;genre=novel
If on a winter's night a traveler~~creator=Italo Calvino;genre=novel
Invisible Cities~~creator=Italo Calvino;genre=novel
The Baron in the Trees~~creator=Italo Calvino;genre=novel
The Name of the Rose~~creator=Umberto Eco;genre=novel
Foucault's Pendulum (novel)~~creator=Umberto Eco;genre=novel
The Tartar Steppe~~creator=Dino Buzzati;genre=novel
Fontamara~~creator=Ignazio Silone;genre=novel
Christ Stopped at Eboli~~creator=Carlo Levi;genre=memoir
The Cloven Viscount~~creator=Italo Calvino;genre=novella
Kristin Lavransdatter~~creator=Sigrid Undset;genre=historical novel trilogy
Independent People~~creator=Halldor Laxness;genre=novel
Hunger (Hamsun novel)~~creator=Knut Hamsun;genre=novel
The Long Ships~~creator=Frans G. Bengtsson;genre=historical novel
The Wonderful Adventures of Nils~~creator=Selma Lagerlof;genre=children's novel
Jerusalem (Lagerlof novel)~~creator=Selma Lagerlof;genre=novel
The Emigrants (Moberg novel)~~creator=Vilhelm Moberg;genre=novel
The Dwarf (Lagerkvist novel)~~creator=Par Lagerkvist;genre=novel
Barabbas (Lagerkvist novel)~~creator=Par Lagerkvist;genre=novel
The Father (Strindberg play)~~creator=August Strindberg;genre=play
Ghosts (Ibsen play)~~creator=Henrik Ibsen;genre=play
"""))
infer=G.infer
