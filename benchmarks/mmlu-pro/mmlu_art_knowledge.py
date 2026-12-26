# SPDX-License-Identifier: Apache-2.0
"""Art and architectural movements, techniques and attributed public works."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("art_knowledge",concept_rows("""
fresco~~painting technique~pigment applied|paints applied;wet plaster|fresh plaster|damp plaster~input=wet plaster
tempera~~painting technique~pigment mixed|colored pigment;egg yolk|egg binder~input=egg yolk
oil painting~~painting technique~pigment suspended|pigment mixed;drying oil|linseed oil~input=drying oil
encaustic~~painting technique~colored pigment|pigments;heated wax|molten beeswax~input=heated wax
watercolor~watercolour~painting technique~water-soluble pigments|pigment dissolved in water;transparent wash|transparent paint|translucent washes~input=water
etching~~printmaking technique~metal plate|metal printing plate;acid bites|acid corrodes|chemical mordant;incised lines|etched lines~input=acid
engraving~~printmaking technique~metal plate|metal printing plate;cut with burin|incised with graver|mechanically incised~input=burin
woodcut~~printmaking technique~wood block|wooden block;raised surface printed|relief printing|carved away non-printing areas~input=wood block
lithography~~printmaking technique~flat stone or plate|flat printing surface;repulsion of oil and water|grease repels water~function=print from chemically differentiated flat surface
screen printing~silkscreen printing|serigraphy~printmaking technique~mesh screen|silk screen;stencil blocks ink|ink passes through unblocked areas~input=mesh screen
chiaroscuro~~artistic technique~contrast of light and dark|light and shadow contrast;modeling volume|three-dimensional form~function=model volume with light and shadow
sfumato~~artistic technique~gradual blending of tones|subtle transitions of tone;soft edges|blurred outlines|smoky transitions~function=soften transitions between tones
tenebrism~~artistic technique~extreme darkness|dominant dark background;dramatic illumination|strong contrast of lit figures and darkness~function=create dramatic illumination
pointillism~~artistic technique~small dots of pure color|tiny separate dots;optically mixed|eye blends colors~function=produce color through optical mixing
impasto~~artistic technique~thick paint|thickly applied paint;visible brushstrokes|raised texture|palpable surface~function=create textured paint surface
linear perspective~~artistic technique~parallel lines converge|receding lines converge;vanishing point|horizon point~function=represent spatial depth geometrically
aerial perspective~atmospheric perspective~artistic technique~distant objects|objects in distance;less distinct and bluish|reduced contrast and cooler colors|lighter and less saturated~function=represent distance through atmosphere
contrapposto~~sculptural pose~weight on one leg|body weight rests on one leg;hips and shoulders tilt|asymmetric balance~function=render natural body stance
relief sculpture~~sculpture type~forms project|raised forms;attached to background|remain attached to supporting surface~function=project sculpture from flat background
bas-relief~low relief~relief sculpture~shallow projection|low projection;sculptural forms|carved figures;background remains close|slightly raised from surface~function=shallow sculptural projection
doric order~~classical architectural order~plain circular capital|simple capital;no base on greek column|unbased greek column;fluted shaft|triglyphs~component=plain capital
ionic order~~classical architectural order~column capital|capital;volutes|scroll-shaped ornaments;slender columns|slender shaft~component=volutes
corinthian order~~classical architectural order~column capital|capital;acanthus leaves|carved acanthus foliage;ornate decoration|elaborate capital~component=acanthus leaves
roman architecture~~classical architectural tradition~arches and vaults|arch and vault;concrete construction|roman concrete;large public structures|monumental engineering~component=concrete
romanesque architecture~~medieval architecture~rounded arches|round arches;thick walls|massive walls;barrel vaults|small windows~component=round arch
gothic architecture~~medieval architecture~pointed arches|pointed arch;ribbed vaults|rib vault;flying buttresses|large stained glass windows~component=pointed arch
baroque art~baroque~artistic movement~dramatic movement|dynamic compositions|theatricality;strong contrast|emotional intensity;seventeenth century|17th century~function=dramatic expression
rococo~~artistic movement~ornate decoration|elaborate ornament;light pastel colors|pastel palette;playful intimate themes|aristocratic leisure~origin=france
neoclassicism~~artistic movement~revival of classical antiquity|greco-roman models;order and restraint|balanced composition;clarity and rationality|moral seriousness~function=revive classical aesthetic
romanticism~~artistic movement~emphasis on emotion|individual imagination;natural sublime|sublime nature;reaction to rationalism|reaction against neoclassical restraint~function=express emotion and imagination
realism~~artistic movement~ordinary contemporary life|everyday subjects;without idealization|reject idealization|truthful representation~function=depict everyday life
impressionism~~artistic movement~fleeting effects of light|changing light;visible brushstrokes|loose brushwork;outdoor painting|plein air~origin=france
expressionism~~artistic movement~subjective emotion|inner feelings;distorted forms|exaggerated forms|unnatural colors~function=express subjective emotion
cubism~~artistic movement~multiple viewpoints|simultaneous perspectives;geometric fragmentation|geometric planes|fractured forms~function=represent multiple viewpoints in planes
fauvism~~artistic movement~bold non-naturalistic color|intense arbitrary colors;expressive color|color for emotional expression;early twentieth century|early 20th century~origin=france
dada~~artistic movement~anti-art|rejects conventional art;absurdity|nonsense|chance;response to world war i|wartime disillusionment~function=challenge artistic conventions
surrealism~~artistic movement~dream imagery|dreamlike imagery;unconscious mind|unconscious processes;unexpected juxtapositions|automatic creation~function=explore unconscious imagination
abstract expressionism~~artistic movement~nonrepresentational painting|abstract painting;gestural brushwork|large color fields;spontaneous expression|individual artistic gesture~origin=united states
pop art~~artistic movement~mass media imagery|popular culture imagery;commercial products|advertising and consumer goods;fine art context|recontextualization as art~function=use mass culture imagery
minimalism~~artistic movement~simple geometric forms|reduced forms;repetition and industrial materials|industrial fabrication;avoid expressive ornament|reduction of expressive content~function=reduce art to essential forms
brutalism~~architectural movement~exposed concrete|raw concrete;massive forms|monumental block forms;structural honesty|visible structural elements~component=exposed concrete
constructivism~~artistic movement~abstract geometric construction|geometric forms;industrial materials|modern industrial production;art for social function|utilitarian purpose~origin=russia
art nouveau~~artistic movement~flowing curvilinear lines|whiplash curves;organic plant motifs|botanical forms;decorative applied arts|integration of decorative arts~function=integrate organic ornament with design
art deco~~artistic movement~streamlined geometric designs|stylized geometric forms;luxurious materials|decorative luxury;machine-age imagery|modern industrial motifs~function=combine geometric ornament and modern luxury
"""),entity_rows("""
mona lisa~la gioconda~creator=leonardo da vinci;genre=renaissance portrait;location=louvre
last supper~the last supper~creator=leonardo da vinci;genre=renaissance mural;location=milan
the school of athens~school of athens~creator=raphael;genre=renaissance fresco;location=vatican city
sistine chapel ceiling~~creator=michelangelo;genre=renaissance fresco;location=vatican city
david by michelangelo~michelangelo's david~creator=michelangelo;genre=renaissance sculpture;location=florence
birth of venus~the birth of venus~creator=sandro botticelli|botticelli;genre=renaissance painting;location=florence
las meninas~~creator=diego velazquez|diego velázquez;genre=baroque painting
the night watch~night watch~creator=rembrandt;genre=baroque painting
the calling of saint matthew~calling of saint matthew~creator=caravaggio;genre=baroque painting;location=rome
the ecstasy of saint teresa~ecstasy of saint teresa~creator=gian lorenzo bernini|bernini;genre=baroque sculpture;location=rome
oath of the horatii~the oath of the horatii~creator=jacques-louis david;genre=neoclassical painting;location=louvre
liberty leading the people~~creator=eugene delacroix|eugène delacroix;genre=romantic painting
the raft of the medusa~raft of the medusa~creator=theodore gericault|théodore géricault;genre=romantic painting
impression, sunrise~impression sunrise~creator=claude monet;genre=impressionism
a sunday afternoon on the island of la grande jatte~a sunday on la grande jatte~creator=georges seurat;genre=pointillism
the starry night~starry night~creator=vincent van gogh;genre=post-impressionism
the scream~scream~creator=edvard munch;genre=expressionism
les demoiselles d'avignon~~creator=pablo picasso;genre=proto-cubism
guernica~~creator=pablo picasso;genre=cubism;year=1937
the persistence of memory~persistence of memory~creator=salvador dali|salvador dalí;genre=surrealism
american gothic~~creator=grant wood;genre=regionalism
nighthawks~~creator=edward hopper;genre=american realism
the thinker~~creator=auguste rodin;genre=sculpture
fountain by duchamp~duchamp's fountain~creator=marcel duchamp;genre=readymade;year=1917
the great wave off kanagawa~great wave off kanagawa~creator=katsushika hokusai|hokusai;genre=ukiyo-e
fallingwater~~creator=frank lloyd wright;genre=organic architecture;location=pennsylvania
villa savoye~~creator=le corbusier;genre=modernist architecture;location=france
sagrada familia~sagrada família~creator=antoni gaudi|antoni gaudí;location=barcelona
the crystal palace~crystal palace~creator=joseph paxton;genre=victorian architecture;year=1851;location=london
"""))
infer=G.infer
