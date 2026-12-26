# SPDX-License-Identifier: Apache-2.0
"""Titles and authors of independently authored concert works; no notes or musical passages."""
from mmlu_knowledge_relations import KnowledgeGraph,entity
ROWS="""
Johann Sebastian Bach|The Well-Tempered Clavier;The Art of Fugue;The Musical Offering;St Matthew Passion;St John Passion;Christmas Oratorio
George Frideric Handel|Messiah;Samson by Handel;Judas Maccabaeus;Saul by Handel;Jephtha;Solomon by Handel
Antonio Vivaldi|The Four Seasons;L'estro armonico;La stravaganza;Il cimento dell'armonia e dell'inventione
Joseph Haydn|The Seasons by Haydn;The Seven Last Words of Our Saviour on the Cross;London Symphonies;Paris Symphonies
Wolfgang Amadeus Mozart|Eine kleine Nachtmusik;Gran Partita;Coronation Mass;Great Mass in C Minor;Requiem by Mozart;Jupiter Symphony;Haffner Symphony;Prague Symphony;Linz Symphony
Ludwig van Beethoven|Eroica Symphony;Choral Symphony;Missa solemnis;Moonlight Sonata;Appassionata Sonata;Waldstein Sonata;Pathétique Sonata;Hammerklavier Sonata;Grosse Fuge
Franz Schubert|Die schöne Müllerin;Schwanengesang;Trout Quintet;Death and the Maiden Quartet;Unfinished Symphony;Rosamunde Quartet;Wanderer Fantasy
Robert Schumann|Kreisleriana;Fantasiestücke by Schumann;Frauenliebe und -leben;Davidsbündlertänze;Rhenish Symphony;Spring Symphony
Felix Mendelssohn|Songs Without Words;Italian Symphony;Scottish Symphony;Hebrides Overture;Elijah;Paulus
Frédéric Chopin|Polonaise-Fantaisie;Barcarolle by Chopin;Funeral March Sonata
Franz Liszt|Années de pèlerinage;Hungarian Rhapsodies;Dante Symphony;Faust Symphony;Les Préludes;Totentanz;Consolations by Liszt;Liebesträume;Réminiscences de Don Juan
Hector Berlioz|Harold en Italie;Roméo et Juliette by Berlioz;La damnation de Faust;Grande Messe des morts
Johannes Brahms|Academic Festival Overture;Tragic Overture;Variations on a Theme by Haydn;Variations and Fugue on a Theme by Handel
Anton Bruckner|Romantic Symphony;Te Deum by Bruckner
Gustav Mahler|Das Lied von der Erde;Kindertotenlieder;Lieder eines fahrenden Gesellen;Des Knaben Wunderhorn by Mahler;Titan Symphony;Resurrection Symphony
Richard Strauss|Also sprach Zarathustra;Till Eulenspiegels lustige Streiche;Don Juan by Richard Strauss;Death and Transfiguration;Ein Heldenleben;An Alpine Symphony;Don Quixote by Richard Strauss;Metamorphosen;Four Last Songs
Camille Saint-Saëns|The Carnival of the Animals;Danse macabre by Saint-Saëns;Organ Symphony
César Franck|Symphonic Variations by Franck;Prélude Choral et Fugue;Symphony in D minor by Franck
Gabriel Fauré|Requiem by Fauré;Pavane by Fauré;La bonne chanson;Dolly Suite
Paul Dukas|The Sorcerer's Apprentice
Claude Debussy|Prélude à l'après-midi d'un faune;Images pour orchestre;Estampes;Children's Corner;Suite bergamasque;Clair de lune by Debussy;L'isle joyeuse
Maurice Ravel|Boléro;La valse;Rapsodie espagnole;Le Tombeau de Couperin;Gaspard de la nuit;Miroirs;Pavane pour une infante défunte;Ma mère l'Oye
Modest Mussorgsky|Night on Bald Mountain;Songs and Dances of Death
Nikolai Rimsky-Korsakov|Scheherazade by Rimsky-Korsakov;Capriccio espagnol;Russian Easter Festival Overture
Alexander Borodin|In the Steppes of Central Asia
Pyotr Ilyich Tchaikovsky|1812 Overture;Marche slave;Romeo and Juliet Fantasy Overture;Francesca da Rimini by Tchaikovsky;Serenade for Strings by Tchaikovsky;Manfred Symphony;Pathétique Symphony
Sergei Rachmaninoff|Rhapsody on a Theme of Paganini;Isle of the Dead;Symphonic Dances by Rachmaninoff;All-Night Vigil by Rachmaninoff
Jean Sibelius|Karelia Suite;Tapiola;Valse triste;Lemminkäinen Suite
Edvard Grieg|Peer Gynt Suites;Holberg Suite;Lyric Pieces
Bedrich Smetana|Má vlast;Vltava
Antonin Dvorak|New World Symphony;American Quartet;Moravian Duets;The Water Goblin;The Noon Witch
Edward Elgar|Pomp and Circumstance Marches;Introduction and Allegro by Elgar
Gustav Holst|St Paul's Suite;The Hymn of Jesus
Ralph Vaughan Williams|A Sea Symphony;A London Symphony;A Pastoral Symphony by Vaughan Williams;Fantasia on a Theme by Thomas Tallis;The Lark Ascending;Five Variants of Dives and Lazarus
Charles Ives|The Unanswered Question;Central Park in the Dark;Three Places in New England;Concord Sonata
Aaron Copland|Fanfare for the Common Man;Lincoln Portrait;El Salón México
George Gershwin|Rhapsody in Blue;An American in Paris;Cuban Overture
Béla Bartók|Concerto for Orchestra by Bartók;Romanian Folk Dances
Igor Stravinsky|Dumbarton Oaks Concerto;Symphonies of Wind Instruments
Sergei Prokofiev|Classical Symphony;Lieutenant Kijé Suite;Peter and the Wolf
Dmitri Shostakovich|Leningrad Symphony;The Execution of Stepan Razin;Tahiti Trot;From Jewish Folk Poetry
Olivier Messiaen|Quartet for the End of Time;Turangalîla-Symphonie;Vingt regards sur l'enfant-Jésus;Catalogue d'oiseaux
Arnold Schoenberg|Verklärte Nacht;Gurre-Lieder;A Survivor from Warsaw
Anton Webern|Passacaglia by Webern;Five Pieces for Orchestra by Webern
Benjamin Britten|War Requiem;The Young Person's Guide to the Orchestra;Simple Symphony;Serenade for Tenor Horn and Strings
Samuel Barber|Adagio for Strings;Knoxville Summer of 1915
John Cage|4'33";Sonatas and Interludes
Steve Reich|Music for 18 Musicians;Drumming;Different Trains;Tehillim
Philip Glass|Glassworks;Music in Twelve Parts
John Adams|Harmonielehre;Short Ride in a Fast Machine
"""
G=KnowledgeGraph("r33h_instrumental_works",(),tuple(entity(title,creator=author) for author,titles in (r.split("|") for r in ROWS.strip().splitlines()) for title in titles.split(";")))
infer=G.infer
