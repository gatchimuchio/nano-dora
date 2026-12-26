# SPDX-License-Identifier: Apache-2.0
"""Muscular actions of hip knee leg and foot."""
from mmlu_r30s_common import make_graph
G=make_graph("lower_limb_muscles_r32","""
iliacus^^hip flexor muscle^iliac fossa origin;joins psoas tendon at lesser trochanter^function=hip flexion
psoas major^^hip flexor muscle^lumbar vertebral origins;inserts on lesser trochanter^function=hip flexion
gluteus maximus^^gluteal muscle^largest superficial buttock muscle;extends hip powerfully^function=hip extension;innervation=inferior gluteal nerve
gluteus medius^^gluteal muscle^lateral iliac origin;stabilizes pelvis during single leg stance^function=hip abduction;innervation=superior gluteal nerve
gluteus minimus^^gluteal muscle^deepest of main gluteal muscles;inserts anterior greater trochanter^function=hip abduction;innervation=superior gluteal nerve
tensor fasciae latae^^hip muscle^anterior lateral hip muscle;tenses iliotibial tract^function=hip abduction;innervation=superior gluteal nerve
piriformis^^deep gluteal muscle^anterior sacral origin;passes through greater sciatic foramen^function=hip external rotation
obturator internus^^deep gluteal muscle^medial obturator membrane origin;tendon traverses lesser sciatic foramen^function=hip external rotation
obturator externus^^hip muscle^external obturator membrane origin;inserts trochanteric fossa^function=hip external rotation
superior gemellus^^deep gluteal muscle^ischial spine origin;joins internal obturator tendon superiorly^function=hip external rotation
inferior gemellus^^deep gluteal muscle^upper ischial tuberosity origin;joins internal obturator tendon inferiorly^function=hip external rotation
quadratus femoris^^deep gluteal muscle^rectangular muscle from ischial tuberosity;inserts intertrochanteric crest^function=hip external rotation
adductor longus^^medial thigh muscle^pubic body origin;middle linea aspera insertion^function=hip adduction;innervation=obturator nerve
adductor brevis^^medial thigh muscle^inferior pubic ramus origin;proximal linea aspera insertion^function=hip adduction
adductor magnus^^medial thigh muscle^large adductor with hamstring portion;extends to adductor tubercle^function=hip adduction
gracilis^^medial thigh muscle^slender superficial medial thigh;inserts medial proximal tibia^function=hip adduction
pectineus^^medial thigh muscle^superior pubic ramus origin;inserts pectineal line^function=hip adduction
sartorius^^anterior thigh muscle^long diagonal strap across thigh;anterior superior iliac spine origin^function=hip and knee flexion
rectus femoris^^quadriceps muscle^anterior inferior iliac spine origin;crosses both hip and knee^function=knee extension;innervation=femoral nerve
vastus lateralis^^quadriceps muscle^large lateral extensor of thigh;greater trochanter region origin^function=knee extension;innervation=femoral nerve
vastus medialis^^quadriceps muscle^distal medial oblique fibers;contributes medial patellar stabilization^function=knee extension;innervation=femoral nerve
vastus intermedius^^quadriceps muscle^deep to rectus femoris;anterior femoral shaft origin^function=knee extension;innervation=femoral nerve
biceps femoris^^hamstring muscle^long and short heads;inserts on fibular head^function=knee flexion
semitendinosus^^hamstring muscle^cordlike distal medial tendon;contributes pes anserinus^function=knee flexion
semimembranosus^^hamstring muscle^broad flat proximal tendon;posteromedial tibial condyle insertion^function=knee flexion
popliteus^^posterior knee muscle^small deep oblique muscle behind knee;unlocks extended knee^function=initiate knee flexion
tibialis anterior^^anterior leg muscle^tendon crosses anterior ankle medially;dorsiflexes and inverts foot^function=ankle dorsiflexion;innervation=deep fibular nerve
extensor hallucis longus^^anterior leg muscle^deep anterior leg tendon;extends great toe distal phalanx^function=great toe extension
extensor digitorum longus^^anterior leg muscle^four tendons across dorsal foot;extends lateral four toes^function=toe extension
fibularis tertius^peroneus tertius^anterior leg muscle^distal fifth metatarsal dorsal insertion;assists dorsiflexion and eversion^function=foot eversion
fibularis longus^peroneus longus^lateral leg muscle^tendon courses beneath cuboid;inserts plantar first metatarsal region^function=foot eversion;innervation=superficial fibular nerve
fibularis brevis^peroneus brevis^lateral leg muscle^tendon behind lateral malleolus;inserts fifth metatarsal tuberosity^function=foot eversion
gastrocnemius^^posterior leg muscle^two superficial calf heads;crosses knee and ankle^function=ankle plantarflexion
soleus^^posterior leg muscle^deep broad calf muscle;does not cross knee^function=ankle plantarflexion
plantaris^^posterior leg muscle^small proximal lateral belly;very long slender distal tendon^function=weak plantarflexion
tibialis posterior^^deep posterior leg muscle^medial ankle tendon;supports medial longitudinal arch^function=foot inversion
flexor hallucis longus^^deep posterior leg muscle^tendon behind medial malleolus;flexes distal great toe^function=great toe flexion
flexor digitorum longus^^deep posterior leg muscle^tibial origin and four plantar tendons;flexes lateral four toe distal joints^function=toe flexion
quadratus plantae^^intrinsic foot muscle^calcaneal origin;redirects long digital flexor pull^function=assist toe flexion
abductor hallucis^^intrinsic foot muscle^superficial medial plantar compartment;abducts great toe^function=great toe abduction
abductor digiti minimi of foot^^intrinsic foot muscle^lateral border of plantar foot;abducts fifth toe^function=fifth toe abduction
""")
infer=G.infer
