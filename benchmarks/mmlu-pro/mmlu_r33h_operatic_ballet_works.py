# SPDX-License-Identifier: Apache-2.0
"""Bibliographic knowledge of operas and ballets; no recording or musical material."""
from mmlu_knowledge_relations import KnowledgeGraph,entity
OPERAS="""
Claudio Monteverdi|L'Orfeo;L'incoronazione di Poppea;Il ritorno d'Ulisse in patria
George Frideric Handel|Giulio Cesare;Rodelinda;Alcina;Ariodante;Rinaldo;Serse;Tamerlano;Partenope
Christoph Willibald Gluck|Alceste;Iphigénie en Tauride;Iphigénie en Aulide
Wolfgang Amadeus Mozart|Idomeneo;Die Entführung aus dem Serail;Don Giovanni;Così fan tutte;La clemenza di Tito;Die Zauberflöte
Carl Maria von Weber|Der Freischütz;Euryanthe
Gioachino Rossini|The Barber of Seville;La Cenerentola;L'italiana in Algeri;Semiramide;Guillaume Tell;Il turco in Italia;Tancredi;Otello by Rossini
Vincenzo Bellini|Norma;La sonnambula;I puritani;I Capuleti e i Montecchi;Beatrice di Tenda
Gaetano Donizetti|L'elisir d'amore;Lucia di Lammermoor;Don Pasquale;La fille du régiment;Anna Bolena;Maria Stuarda;Roberto Devereux;Lucrezia Borgia;Poliuto
Giacomo Meyerbeer|Robert le diable;Les Huguenots;Le prophète;L'Africaine
Hector Berlioz|Les Troyens;Benvenuto Cellini;Béatrice et Bénédict
Richard Wagner|Rienzi;Der fliegende Holländer;Tannhäuser;Lohengrin;Tristan und Isolde;Die Meistersinger von Nürnberg;Das Rheingold;Die Walküre;Siegfried;Götterdämmerung
Giuseppe Verdi|Nabucco;I Lombardi alla prima crociata;Ernani;Macbeth by Verdi;I masnadieri;Luisa Miller;Stiffelio;Il trovatore;Simon Boccanegra;La forza del destino;Aida;Otello by Verdi
Charles Gounod|Faust by Gounod;Roméo et Juliette by Gounod
Georges Bizet|Carmen;Les pêcheurs de perles;La jolie fille de Perth
Camille Saint-Saëns|Samson et Dalila
Jules Massenet|Manon;Werther;Thaïs;Le Cid;Cendrillon
Jacques Offenbach|Les contes d'Hoffmann
Modest Mussorgsky|Khovanshchina
Alexander Borodin|Prince Igor
Nikolai Rimsky-Korsakov|The Snow Maiden;Sadko;The Tale of Tsar Saltan;The Legend of the Invisible City of Kitezh
Pyotr Ilyich Tchaikovsky|Iolanta;Mazeppa
Bedrich Smetana|Libuše;Dalibor
Antonin Dvorak|The Devil and Kate;The Jacobin
Leos Janacek|Jenůfa;Káťa Kabanová;The Cunning Little Vixen;From the House of the Dead
Pietro Mascagni|Cavalleria rusticana
Ruggero Leoncavallo|Pagliacci
Giacomo Puccini|Le Villi;Edgar;Manon Lescaut by Puccini;La bohème;Tosca;Madama Butterfly;La fanciulla del West;La rondine;Il tabarro;Suor Angelica;Gianni Schicchi;Turandot
Richard Strauss|Elektra;Der Rosenkavalier;Ariadne auf Naxos;Die Frau ohne Schatten;Arabella;Capriccio
Claude Debussy|Pelléas et Mélisande
Maurice Ravel|L'heure espagnole;L'enfant et les sortilèges
Arnold Schoenberg|Erwartung;Moses und Aron
Igor Stravinsky|The Rake's Progress;The Nightingale by Stravinsky
Sergei Prokofiev|The Love for Three Oranges;The Fiery Angel;War and Peace by Prokofiev;Betrothal in a Monastery
Benjamin Britten|Peter Grimes;The Rape of Lucretia;Albert Herring;The Turn of the Screw;A Midsummer Night's Dream by Britten;Death in Venice by Britten
Francis Poulenc|Dialogues des Carmélites;La voix humaine
Olivier Messiaen|Saint François d'Assise
George Gershwin|Porgy and Bess
John Adams|Nixon in China;Doctor Atomic
Philip Glass|Einstein on the Beach;Satyagraha by Philip Glass;Akhnaten
"""
BALLET="""
Adolphe Adam|Giselle;Le Corsaire
Léo Delibes|Coppélia;Sylvia
Pyotr Ilyich Tchaikovsky|Swan Lake;The Sleeping Beauty by Tchaikovsky;The Nutcracker
Alexander Glazunov|Raymonda;The Seasons by Glazunov
Igor Stravinsky|Pulcinella;Apollo by Stravinsky;Agon
Maurice Ravel|Daphnis et Chloé
Claude Debussy|Jeux
Sergei Prokofiev|Romeo and Juliet by Prokofiev;Cinderella by Prokofiev;The Stone Flower
Aram Khachaturian|Gayane;Spartacus by Khachaturian
Aaron Copland|Billy the Kid;Rodeo;Appalachian Spring
Béla Bartók|The Wooden Prince;The Miraculous Mandarin
Dmitri Shostakovich|The Golden Age by Shostakovich;The Bolt;The Limpid Stream
Erik Satie|Parade;Relâche
"""
G=KnowledgeGraph("r33h_operatic_ballet_works",(),tuple(entity(title,creator=author,genre=genre) for genre,rows in (("opera",OPERAS),("ballet",BALLET)) for author,titles in (r.split("|") for r in rows.strip().splitlines()) for title in titles.split(";")))
infer=G.infer
