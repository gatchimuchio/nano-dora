# SPDX-License-Identifier: Apache-2.0
"""Authorship of notable paintings, prints and sculpture. No visual asset reproduction."""
from mmlu_knowledge_relations import KnowledgeGraph,entity
ROWS="""
Giotto|Scrovegni Chapel frescoes;Ognissanti Madonna;Lamentation of Christ by Giotto
Duccio|Maestà of Duccio;Rucellai Madonna
Simone Martini|Annunciation with St Margaret and St Ansanus
Piero della Francesca|The Baptism of Christ by Piero della Francesca;The Flagellation of Christ by Piero della Francesca;The Resurrection by Piero della Francesca;The Legend of the True Cross;Brera Madonna
Masaccio|The Tribute Money;Holy Trinity by Masaccio;Expulsion from the Garden of Eden by Masaccio
Fra Angelico|San Marco Annunciation
Paolo Uccello|The Battle of San Romano
Andrea Mantegna|Lamentation over the Dead Christ;Camera degli Sposi;Saint Sebastian by Mantegna
Sandro Botticelli|Venus and Mars by Botticelli;Adoration of the Magi by Botticelli;Mystic Nativity
Leonardo da Vinci|The Last Supper by Leonardo da Vinci;Virgin of the Rocks;Lady with an Ermine;Vitruvian Man;Saint John the Baptist by Leonardo
Michelangelo|Pietà by Michelangelo;Moses by Michelangelo;The Creation of Adam;The Last Judgment by Michelangelo;Doni Tondo
Raphael|Sistine Madonna;The Transfiguration by Raphael;La Fornarina;The Disputation of the Holy Sacrament
Titian|Assumption of the Virgin by Titian;Venus of Urbino;Bacchus and Ariadne;Diana and Actaeon;Diana and Callisto;The Rape of Europa by Titian
Giorgione|The Tempest by Giorgione;Sleeping Venus
Tintoretto|Miracle of the Slave;The Last Supper by Tintoretto
Paolo Veronese|The Wedding at Cana by Veronese;The Feast in the House of Levi
Jan van Eyck|Portrait of a Man in a Red Turban;Madonna of Chancellor Rolin
Rogier van der Weyden|Descent from the Cross by Rogier van der Weyden
Hieronymus Bosch|The Haywain Triptych
Pieter Bruegel the Elder|The Peasant Wedding;The Tower of Babel by Bruegel;Netherlandish Proverbs;Children's Games by Bruegel
Albrecht Dürer|Melencolia I;Knight Death and the Devil;Saint Jerome in His Study by Dürer;Young Hare;The Four Horsemen of the Apocalypse by Dürer
Hans Holbein the Younger|Portrait of Sir Thomas More
El Greco|The Burial of the Count of Orgaz;View of Toledo;The Opening of the Fifth Seal
Caravaggio|The Conversion of Saint Paul by Caravaggio;Judith Beheading Holofernes by Caravaggio;Supper at Emmaus by Caravaggio;The Entombment of Christ by Caravaggio
Artemisia Gentileschi|Judith Slaying Holofernes by Artemisia Gentileschi;Susanna and the Elders by Artemisia Gentileschi;Self-Portrait as the Allegory of Painting
Peter Paul Rubens|The Elevation of the Cross;The Descent from the Cross by Rubens;The Judgment of Paris by Rubens;Marie de' Medici cycle;The Three Graces by Rubens
Anthony van Dyck|Charles I at the Hunt
Diego Velázquez|The Surrender of Breda;The Spinners;The Rokeby Venus;Portrait of Pope Innocent X
Rembrandt|The Return of the Prodigal Son;The Jewish Bride;The Storm on the Sea of Galilee;The Syndics of the Drapers' Guild
Johannes Vermeer|Girl with a Pearl Earring;The Milkmaid;View of Delft;The Art of Painting;Woman Holding a Balance;The Little Street;The Astronomer by Vermeer
Frans Hals|Laughing Cavalier;The Banquet of the Officers of the St George Militia Company
Gian Lorenzo Bernini|Apollo and Daphne by Bernini;David by Bernini;The Rape of Proserpina by Bernini
Nicolas Poussin|Et in Arcadia ego;The Rape of the Sabine Women by Poussin
Claude Lorrain|Seaport with the Embarkation of the Queen of Sheba
Jean-Antoine Watteau|Pilgrimage to the Isle of Cythera;The Shop Sign of Gersaint
François Boucher|The Toilet of Venus;Madame de Pompadour by Boucher
Jean-Honoré Fragonard|The Swing by Fragonard;The Stolen Kiss
Jacques-Louis David|The Death of Marat;The Death of Socrates;The Coronation of Napoleon;Napoleon Crossing the Alps
Jean-Auguste-Dominique Ingres|La Grande Odalisque;The Turkish Bath;The Valpinçon Bather;Portrait of Monsieur Bertin
Francisco Goya|The Second of May 1808;Saturn Devouring His Son;The Naked Maja;The Clothed Maja;The Sleep of Reason Produces Monsters;The Family of Charles IV
Caspar David Friedrich|Wanderer above the Sea of Fog;The Abbey in the Oakwood;The Monk by the Sea;The Sea of Ice
J. M. W. Turner|Rain Steam and Speed;The Slave Ship;Snow Storm Steam-Boat off a Harbour's Mouth
John Constable|Salisbury Cathedral from the Meadows;The White Horse by Constable
Théodore Géricault|The Charging Chasseur
Eugène Delacroix|The Death of Sardanapalus;Women of Algiers in their Apartment;The Barque of Dante
Gustave Courbet|A Burial at Ornans;The Stone Breakers;The Painter's Studio;The Origin of the World
Jean-François Millet|The Angelus by Millet;The Sower by Millet
Édouard Manet|Olympia by Manet;A Bar at the Folies-Bergère;The Balcony by Manet
Claude Monet|Water Lilies by Monet;Rouen Cathedral series;Haystacks series;The Japanese Bridge
Pierre-Auguste Renoir|Dance at Le Moulin de la Galette;Luncheon of the Boating Party;The Large Bathers by Renoir
Edgar Degas|The Dance Class;L'Absinthe;Little Dancer of Fourteen Years
Berthe Morisot|The Cradle by Morisot;The Harbor at Lorient
Mary Cassatt|The Child's Bath;The Boating Party;Little Girl in a Blue Armchair
Paul Cézanne|The Card Players;Mont Sainte-Victoire series;The Large Bathers by Cézanne
Georges Seurat|Bathers at Asnières;The Circus by Seurat
Paul Gauguin|Where Do We Come From What Are We Where Are We Going;Vision After the Sermon;The Yellow Christ
Vincent van Gogh|Café Terrace at Night;The Night Café;Wheatfield with Crows;Irises by van Gogh
Henri de Toulouse-Lautrec|At the Moulin Rouge;Moulin Rouge La Goulue
Edvard Munch|Madonna by Munch;The Sick Child by Munch;Anxiety by Munch
Gustav Klimt|The Kiss by Klimt;Portrait of Adele Bloch-Bauer I;The Tree of Life by Klimt;Judith and the Head of Holofernes
Egon Schiele|Death and the Maiden by Schiele;Seated Woman with Bent Knee
Henri Matisse|The Joy of Life;Woman with a Hat;The Red Studio;The Dance by Matisse;The Snail
Pablo Picasso|The Old Guitarist;Girl Before a Mirror
Georges Braque|Violin and Candlestick;Houses at L'Estaque
Wassily Kandinsky|Composition VII;Yellow Red Blue;Several Circles
Kazimir Malevich|Black Square by Malevich;White on White by Malevich
Piet Mondrian|Broadway Boogie Woogie;Victory Boogie Woogie
Marcel Duchamp|Nude Descending a Staircase No. 2;The Bride Stripped Bare by Her Bachelors Even
Salvador Dalí|The Elephants by Dalí;The Temptation of Saint Anthony by Dalí
René Magritte|Time Transfixed;Le Faux Miroir
Joan Miró|The Tilled Field;The Harlequin's Carnival
Frida Kahlo|The Broken Column;Self-Portrait with Thorn Necklace and Hummingbird
Diego Rivera|Detroit Industry Murals;Man at the Crossroads
Edward Hopper|Automat;House by the Railroad
Grant Wood|The Midnight Ride of Paul Revere by Grant Wood
Jackson Pollock|Autumn Rhythm;Blue Poles;Lavender Mist
Mark Rothko|Seagram Murals
Andy Warhol|Marilyn Diptych
Roy Lichtenstein|Whaam!;Drowning Girl
Hokusai|Thirty-six Views of Mount Fuji;Red Fuji
Hiroshige|The Fifty-three Stations of the Tokaido;One Hundred Famous Views of Edo
Yayoi Kusama|Infinity Mirrored Room
"""
G=KnowledgeGraph("r33h_visual_art_works",(),tuple(entity(title,creator=author) for author,titles in (r.split("|") for r in ROWS.strip().splitlines()) for title in titles.split(";")))
infer=G.infer
