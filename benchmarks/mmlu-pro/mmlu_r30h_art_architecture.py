# SPDX-License-Identifier: Apache-2.0
"""Independent domain concept and entity relations; benchmark-blind declarations."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r30h_art_architecture",concept_rows("""
mosaic~~art technique~small pieces of material|tesserae;assembled into image or pattern|stones glass or ceramic pieces~function=create image from tesserae
collage~~art technique~assembled paper or materials|cut materials affixed to surface;composition from fragments|pasted elements~function=compose image through assembled fragments
assemblage~~art technique~three-dimensional objects|found items combined;constructed composite artwork|assembled everyday materials~function=create three-dimensional composite work
photomontage~~art technique~multiple photographic images|photo fragments combined;composite image|recombined photographic elements~function=construct composite photographs
frottage~~art technique~paper over textured surface|rubbing with pencil;captures underlying texture|transfer texture by rubbing~function=transfer surface texture through rubbing
trompe-l'oeil~~art technique~illusion of three dimensions|highly realistic depiction;tricks viewer into perceiving actual object|visual deception~function=create illusion of physical reality
anamorphosis~~art technique~distorted projection|image appears distorted;correct view from particular angle or mirror|special viewpoint restores image~function=encode image for unusual viewpoint
foreshortening~~art technique~object extends toward viewer|depth-oriented form;depicted length compressed|perspective projection~function=represent depth through shortened appearance
negative space~~visual concept~unoccupied area surrounding subject|empty area between forms;defines positive forms|visual composition~function=shape relationships around subjects
complementary colors~~color relationship~opposite positions on color wheel|opposite hues;strong visual contrast|paired opposing colors~function=create contrast between opposing hues
analogous colors~~color relationship~adjacent hues on color wheel|neighboring colors;harmonious relationship|similar hue family~function=create hue continuity
monochromatic scheme~~color scheme~single hue|one basic color;varied shades and tints|different values or saturation~function=organize composition around one hue
triadic color scheme~~color scheme~three colors equally spaced on color wheel|three evenly separated hues;balanced contrast|three-part color relationship~function=organize balanced color contrast
hue~~color property~color family|red blue green color identity;distinguished from brightness and saturation|basic chromatic category~function=identify chromatic category
color saturation~~color property~purity or intensity of hue|degree of chromatic intensity;varies from gray to vivid color|colorfulness relative to neutral~function=measure chromatic intensity
color value~~color property~lightness or darkness|relative brightness;varies from dark to light|independent of hue naming~function=describe light-dark tonal difference
triptych~~artwork form~three panels|three-part artwork;panels arranged together|central and side panels~function=organize artwork in three sections
diptych~~artwork form~two panels|two-part artwork;paired panels form whole|hinged or connected pair~function=organize artwork in two sections
altarpiece~~artwork form~artwork associated with altar|placed behind or above altar;religious imagery|liturgical setting~function=provide visual focus for altar
iconography~~art historical method~identify images and symbols|recognize depicted subjects;conventional symbolic meanings|interpret subject matter~function=identify conventional visual meanings
iconology~~art historical method~interprets deeper cultural meaning|underlying ideological worldview;historical cultural context of images|beyond subject identification~function=interpret cultural significance of images
architrave~~architectural element~horizontal beam|directly rests above columns;lowest entablature part|classical architectural order~function=span above columns
frieze architecture~~architectural element~horizontal decorative band|middle entablature section;between architrave and cornice|often sculptured panel~function=provide decorative horizontal register
cornice~~architectural element~projecting horizontal molding|crowns upper portion;projects beyond wall or entablature|topmost classical entablature element~function=cap and ornament upper edge
pediment~~architectural element~triangular gable|classical roof gable;above horizontal entablature|triangular architectural field~function=complete gabled facade
voussoir~~architectural element~wedge-shaped stone|wedge masonry unit;forms arch ring|compression arch component~function=construct load-bearing arch
keystone architecture~~architectural element~central wedge at arch apex|topmost voussoir;locks arch geometry|central arch stone~function=complete arch compression structure
pendentive~~architectural element~curved triangular surface|spherical triangular segment;transition square bay to circular dome|supports dome above square space~function=mediate square support to circular dome
squinch~~architectural element~corner arch or corbeling|bridges square room corners;transitions to polygonal dome base|corner support~function=transition square plan to dome support
flying buttress~~architectural element~arched exterior support|external masonry arch;transfers lateral vault thrust|Gothic church support~function=transfer outward thrust to external pier
rib vault~~architectural element~intersecting structural ribs|ribbed framework;supports vault webs|medieval stone vault~function=organize vault forces through ribs
tracery~~architectural ornament~decorative stone framework|stone divisions in window;Gothic elaborate patterns|window openings filled by branching forms~function=divide and ornament architectural openings
clerestory~~architectural element~upper level windows|high wall punctuated by windows;admits daylight above adjacent roofs|elevated interior illumination~function=admit light into upper interior
ambulatory~~architectural element~passage around choir or apse|walkway encircles sanctuary;circulation behind altar|church circulation path~function=permit circulation around sanctuary
narthex~~architectural element~entrance vestibule|western entry space;before nave|church entrance hall~function=mediate entry into church
transept~~architectural element~crosswise arm of church|transverse part intersects nave;forms cross-shaped plan|perpendicular to nave~function=provide transverse church space
nave~~architectural element~main longitudinal church space|central hall;congregational seating or standing|between entry and crossing~function=accommodate congregation
apse~~architectural element~semicircular or polygonal termination|curved end recess;at church sanctuary end|often contains altar~function=terminate sacred interior axis
vernacular architecture~~architectural approach~local traditional building practices|regional building traditions;respond to local climate and materials|community-derived construction~function=build according to local traditions
international style~~architectural movement~rectilinear volumes|simple geometric buildings;glass steel and concrete|minimal applied ornament~function=express modern standardized architecture
bauhaus~~art and design movement~integrate art craft and technology|unify workshop design and industry;German design school|functional design education~origin=germany
de stijl~~art and design movement~horizontal and vertical lines|rectangular forms;primary colors and neutral tones|abstract geometric reduction~origin=netherlands
suprematism~~art movement~pure geometric abstraction|simple geometric shapes;nonobjective visual composition|Russian avant-garde~origin=russia
futurism art~~art movement~modern speed and technology|dynamic movement and machines;Italian avant-garde|rejects static traditional representations~origin=italy
op art~~art movement~geometric visual patterns|repeated contrasting patterns;optical illusions of movement|perceptual instability~function=generate optical perceptual effects
conceptual art~~art movement~idea takes priority over material object|concept over craft;artwork may be instruction or documentation|conceptual proposition central~function=foreground artistic idea
installation art~~art form~spatial arrangement of materials|constructed environment;viewer enters or encounters site|experience of whole space~function=organize immersive spatial experience
performance art~~art form~live action by artist or participant|body and time as medium;event-based artistic expression|performed action constitutes artwork~function=make action the artistic medium
"""),entity_rows("""
ghent altarpiece~~creator=jan van eyck|hubert van eyck;genre=early netherlandish painting;location=ghent
arnolfini portrait~~creator=jan van eyck;genre=oil painting
the garden of earthly delights~garden of earthly delights~creator=hieronymus bosch;genre=triptych
the hunters in the snow~hunters in the snow~creator=pieter bruegel the elder;genre=painting
primavera painting~primavera~creator=sandro botticelli;genre=tempera painting
adoration of the magi gentile~~creator=gentile da fabriano;genre=painting
the anatomy lesson of dr nicolaes tulp~anatomy lesson of dr tulp~creator=rembrandt;genre=painting
the milkmaid painting~vermeer milkmaid~creator=johannes vermeer;genre=painting
the third of may 1808 painting~third of may 1808~creator=francisco goya;genre=painting
the hay wain~hay wain~creator=john constable;genre=landscape painting
the fighting temeraire~fighting temeraire~creator=j. m. w. turner;genre=painting
the gleaners~gleaners~creator=jean-francois millet;genre=painting
olympia painting~manet olympia~creator=edouard manet;genre=painting
luncheon on the grass~le dejeuner sur l'herbe~creator=edouard manet;genre=painting
a bar at the folies-bergere~~creator=edouard manet;genre=painting
the potato eaters~potato eaters~creator=vincent van gogh;genre=painting
the bedroom painting~bedroom in arles~creator=vincent van gogh;genre=painting
the kiss klimt~klimt the kiss~creator=gustav klimt;genre=painting
the kiss rodin~rodin the kiss~creator=auguste rodin;genre=sculpture
the burghers of calais~burghers of calais~creator=auguste rodin;genre=sculpture
the weeping woman~~creator=pablo picasso;genre=painting
black square painting~black square~creator=kazimir malevich;genre=suprematism
composition with red blue and yellow~~creator=piet mondrian;genre=de stijl
the treachery of images~treachery of images~creator=rene magritte;genre=surrealism
the son of man painting~son of man~creator=rene magritte;genre=surrealism
the two fridas~~creator=frida kahlo;genre=painting
campbell's soup cans~~creator=andy warhol;genre=pop art
bird in space~~creator=constantin brancusi;genre=sculpture
sudden shower over shin-ohashi bridge and atake~~creator=utagawa hiroshige;genre=woodblock print
the plum garden in kameido~~creator=utagawa hiroshige;genre=woodblock print
travelers among mountains and streams~~creator=fan kuan;genre=landscape painting
a thousand li of rivers and mountains~~creator=wang ximeng;genre=landscape painting
along the river during the qingming festival~~creator=zhang zeduan;genre=handscroll
pazzi chapel~~creator=filippo brunelleschi;location=florence
santa maria del fiore dome~florence cathedral dome~creator=filippo brunelleschi;location=florence
san carlo alle quattro fontane~~creator=francesco borromini;location=rome
st peter's square~~creator=gian lorenzo bernini;location=vatican city
villa rotunda~villa capra la rotonda~creator=andrea palladio;location=vicenza
royal pavilion brighton~~creator=john nash;location=brighton
crystal palace 1851~~creator=joseph paxton;location=london
casa batllo~~creator=antoni gaudi;location=barcelona
casa mila~la pedrera~creator=antoni gaudi;location=barcelona
seagram building~~creator=ludwig mies van der rohe|philip johnson;location=new york city
barcelona pavilion~~creator=ludwig mies van der rohe|lilly reich;location=barcelona
farnsworth house~~creator=ludwig mies van der rohe;location=illinois
guggenheim museum bilbao~~creator=frank gehry;location=bilbao
centre pompidou~~creator=renzo piano|richard rogers;location=paris
"""))
infer=G.infer
