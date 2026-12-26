# SPDX-License-Identifier: Apache-2.0
"""Muscular actions and anatomical attachments of shoulder and upper limb."""
from mmlu_r30s_common import make_graph
G=make_graph("upper_limb_muscles_r32","""
supraspinatus^^rotator cuff muscle^supraspinous fossa origin;initiates arm abduction^function=initiate shoulder abduction;innervation=suprascapular nerve
infraspinatus^^rotator cuff muscle^infraspinous fossa origin;externally rotates humerus^function=external rotation of shoulder;innervation=suprascapular nerve
teres minor^^rotator cuff muscle^lateral scapular border origin;externally rotates humerus^function=external rotation of shoulder;innervation=axillary nerve
subscapularis^^rotator cuff muscle^subscapular fossa origin;medially rotates humerus^function=internal rotation of shoulder;innervation=subscapular nerves
teres major^^shoulder muscle^inferior scapular region origin;adducts and medially rotates humerus^function=shoulder adduction;innervation=lower subscapular nerve
deltoid^^shoulder muscle^origin along acromion and scapular spine;abducts upper arm after initial elevation^function=shoulder abduction;innervation=axillary nerve
trapezius^^back muscle^superficial broad triangular upper back;rotates and elevates scapula^function=scapular elevation;innervation=accessory nerve
latissimus dorsi^^back muscle^broad lower back origin;extends adducts and medially rotates humerus^function=shoulder extension;innervation=thoracodorsal nerve
rhomboid major^^back muscle^thoracic spinous process origin;retracts medial border of scapula^function=scapular retraction;innervation=dorsal scapular nerve
rhomboid minor^^back muscle^lower cervical upper thoracic spine origin;retracts scapula superior to rhomboid major^function=scapular retraction;innervation=dorsal scapular nerve
levator scapulae^^neck muscle^upper cervical transverse processes origin;elevates superior medial scapula^function=scapular elevation;innervation=dorsal scapular nerve
serratus anterior^^pectoral girdle muscle^digitations on lateral ribs;protracts scapula while holding it to thorax^function=scapular protraction;innervation=long thoracic nerve
pectoralis major^^pectoral muscle^broad anterior chest fan;adducts humerus^function=shoulder adduction;innervation=pectoral nerves
pectoralis minor^^pectoral muscle^third to fifth rib origin;draws coracoid anteriorly and inferiorly^function=scapular stabilization;innervation=medial pectoral nerve
coracobrachialis^^anterior arm muscle^coracoid process origin;flexes and adducts humerus^function=shoulder flexion;innervation=musculocutaneous nerve
biceps brachii^^anterior arm muscle^two proximal heads;supinates forearm and flexes elbow^function=forearm supination;innervation=musculocutaneous nerve
brachialis^^anterior arm muscle^distal anterior humerus origin;flexes elbow irrespective of rotation^function=elbow flexion;innervation=musculocutaneous nerve
triceps brachii^^posterior arm muscle^three proximal heads;olecranon insertion^function=elbow extension;innervation=radial nerve
anconeus^^posterior arm muscle^lateral epicondyle origin;assists elbow extension^function=elbow extension;innervation=radial nerve
brachioradialis^^forearm muscle^lateral supracondylar ridge origin;flexes elbow in midprone position^function=elbow flexion;innervation=radial nerve
pronator teres^^forearm muscle^medial epicondyle and coronoid origins;pronates forearm near elbow^function=forearm pronation;innervation=median nerve
pronator quadratus^^forearm muscle^square distal anterior forearm;rotates radius over ulna^function=forearm pronation;innervation=anterior interosseous nerve
supinator muscle^^forearm muscle^wraps around proximal radius;rotates palm anteriorly^function=forearm supination;innervation=deep radial nerve
flexor carpi radialis^^forearm muscle^anterior radial sided wrist flexor;abducts wrist toward thumb^function=wrist flexion;innervation=median nerve
flexor carpi ulnaris^^forearm muscle^anterior ulnar sided wrist flexor;adducts wrist toward little finger^function=wrist flexion;innervation=ulnar nerve
palmaris longus^^forearm muscle^long superficial central tendon;tenses palmar aponeurosis^function=tension palmar aponeurosis;innervation=median nerve
flexor digitorum superficialis^^forearm muscle^tendons split around deep flexor tendons;flexes proximal interphalangeal joints^function=proximal interphalangeal flexion
flexor digitorum profundus^^forearm muscle^tendons insert on distal phalanges;flexes distal interphalangeal joints^function=distal interphalangeal flexion
flexor pollicis longus^^forearm muscle^long extrinsic thumb flexor;flexes thumb interphalangeal joint^function=thumb distal flexion
extensor carpi radialis longus^^forearm muscle^lateral supracondylar ridge origin;inserts at second metacarpal base^function=wrist extension
extensor carpi radialis brevis^^forearm muscle^common lateral epicondyle origin;inserts at third metacarpal base^function=wrist extension
extensor carpi ulnaris^^forearm muscle^posterior ulnar wrist tendon;extends and adducts wrist^function=ulnar deviation
extensor digitorum^^forearm muscle^superficial posterior forearm tendons;extends digits two through five^function=finger extension
extensor indicis^^forearm muscle^independent deep index extensor;extra tendon to second digit^function=index finger extension
extensor digiti minimi^^forearm muscle^independent little finger extensor;medial to common digit extensor^function=little finger extension
abductor pollicis longus^^forearm muscle^extensor compartment one tendon;inserts first metacarpal base^function=thumb abduction
extensor pollicis brevis^^forearm muscle^proximal thumb phalanx insertion;extends thumb metacarpophalangeal joint^function=thumb proximal extension
extensor pollicis longus^^forearm muscle^tendon turns around dorsal radial tubercle;extends thumb distal phalanx^function=thumb interphalangeal extension
opponens pollicis^^thenar muscle^rotates first metacarpal across palm;produces thumb opposition^function=thumb opposition
adductor pollicis^^intrinsic hand muscle^two deep palmar heads;draws thumb toward palm^function=thumb adduction
dorsal interossei of hand^^intrinsic hand muscle^four bipennate muscles;abduct fingers from middle digit axis^function=finger abduction
palmar interossei of hand^^intrinsic hand muscle^unipennate palmar muscles;adduct fingers toward middle digit axis^function=finger adduction
lumbricals of hand^^intrinsic hand muscle^arise from deep flexor tendons;flex knuckles while extending interphalangeal joints^function=metacarpophalangeal flexion
""")
infer=G.infer
