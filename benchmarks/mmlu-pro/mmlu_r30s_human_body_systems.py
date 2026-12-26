# SPDX-License-Identifier: Apache-2.0
"""Additional anatomy and physiological structures; educational scope."""
from mmlu_r30s_common import make_graph
G=make_graph("human_body_systems_r30","""
epidermis^^skin layer^outermost layer of skin|superficial skin layer;keratinized stratified squamous epithelium|keratinized epithelium^component=keratinocytes
dermis^^skin layer^connective tissue beneath epidermis|deep to epidermis;contains blood vessels and glands|cutaneous vessels and glands^location=below epidermis
hypodermis^subcutaneous tissue^anatomical layer^below dermis|deep to cutaneous dermis;adipose connective tissue|fat-rich tissue^characteristic=adipose-rich layer
keratinocyte^^skin cell^predominant epidermal cell|most abundant epidermal cell;produces keratin|keratin synthesis^product=keratin
melanocyte^^skin cell^pigment-producing cell|synthesizes melanin;located in basal epidermis|stratum basale^product=melanin
langerhans cell^^skin cell^epidermal dendritic cell|antigen-presenting cell in epidermis;immune surveillance|captures antigens^location=epidermis
merkel cell^^skin cell^basal epidermal mechanoreceptor|touch-associated epidermal cell;slowly adapting touch sensation|light touch detection^function=light-touch sensation
sebaceous gland^^skin gland^secretes sebum|oily secretion;usually associated with hair follicle|opens into follicle^product=sebum
eccrine sweat gland^^skin gland^watery sweat secretion|secretes dilute sweat;thermoregulation by evaporation|cooling through sweat^function=thermoregulation
sarcoplasmic reticulum^^muscle cellular structure^specialized smooth endoplasmic reticulum|muscle endoplasmic reticulum;stores calcium ions|releases calcium for contraction^function=store and release calcium
sarcomere^^muscle structural unit^contractile unit between z discs|extends between z lines;contains thick and thin filaments|actin and myosin filaments^component=actin;component=myosin
z disc^z line^muscle structure^boundary of sarcomere|sarcomere end;anchors thin actin filaments|actin filament anchorage^function=anchor thin filaments
a band^^sarcomere region^full length of thick filaments|myosin filament length;does not shorten during contraction|length remains constant^characteristic=constant length during contraction
i band^^sarcomere region^thin filaments only|actin without thick filament overlap;shortens during contraction|narrows as sarcomere contracts^characteristic=thin-filament-only region
h zone^^sarcomere region^thick filament only central area|myosin-only region in a band;decreases during contraction|narrows with sliding filaments^characteristic=thick-filament-only region
neuromuscular junction^^synaptic structure^synapse between motor neuron and skeletal muscle|motor neuron contacts muscle fiber;acetylcholine neurotransmitter|acetylcholine-mediated transmission^carrier=acetylcholine
motor unit^^neuromuscular structure^one motor neuron|single alpha motor neuron;all skeletal muscle fibers it innervates|group of innervated muscle fibers^component=motor neuron;component=innervated muscle fibers
muscle spindle^^sensory receptor^intrafusal muscle fibers|specialized intrafusal fibers;detects muscle length and rate of stretch|stretch sensing^function=detect muscle stretch
golgi tendon organ^^sensory receptor^receptor within tendon|tendon-associated mechanoreceptor;detects muscle force|responds to tendon tension^function=detect muscle tension
troponin^^contractile regulatory protein^binds calcium through regulatory subunit|calcium-binding troponin c;regulates actin-myosin interaction|regulation of thin filaments^function=regulate muscle contraction
tropomyosin^^contractile regulatory protein^lies along actin filament|long protein on actin;covers myosin binding sites at rest|blocks myosin-binding sites^target=actin
smooth muscle^^muscle tissue^spindle-shaped nonstriated cells|lacks visible striations;involuntary contraction|autonomic or local control^location=walls of hollow organs
cardiac muscle^^muscle tissue^striated branching cells|branched striated fibers;intercalated discs|intercellular junctional discs^location=myocardium
skeletal muscle^^muscle tissue^long multinucleated striated fibers|multinucleated striated cells;usually voluntary control|somatic motor innervation^function=move skeleton
intercalated disc^^cardiac structure^junction between cardiac muscle cells|specialized cardiomyocyte junction;gap junctions and mechanical attachments|electrical and mechanical coupling^function=couple cardiac muscle cells
lens of eye^crystalline lens^ocular structure^transparent biconvex body|transparent focusing structure;changes curvature during accommodation|accommodative shape change^function=focus light on retina
cornea^^ocular structure^transparent anterior eye surface|transparent anterior covering;major refractive surface|refracts incoming light^function=refract incoming light
iris^^ocular structure^colored ring of eye|pigmented muscular ring;controls pupil diameter|adjusts aperture^function=regulate pupil diameter
retina^^ocular structure^light-sensitive neural tissue|photoreceptor-containing tissue;lines posterior eye|inner posterior ocular layer^component=photoreceptors
optic disc^blind spot^ocular structure^optic nerve exits eye|retinal ganglion cell axons converge;no photoreceptors|lacks rods and cones^characteristic=no photoreceptors
cochlea^^auditory structure^spiral inner ear structure|coiled bony labyrinth;contains auditory sensory apparatus|houses organ of corti^function=auditory transduction
tympanic membrane^eardrum^auditory structure^thin membrane separates ear canal from middle ear|boundary of outer and middle ear;vibrates with sound waves|sound-induced vibration^function=transmit sound vibration
auditory ossicles^^auditory structure^malleus incus and stapes|three middle ear bones;transmit mechanical sound vibrations|transfer vibration to oval window^location=middle ear
bile canaliculus^^hepatic structure^tiny channels between hepatocytes|intercellular channels between liver cells;receive bile secretions|transport bile from hepatocytes^function=collect bile
hepatic portal vein^^blood vessel^carries blood from digestive organs|drains gastrointestinal tract;delivers to liver before systemic circulation|blood flows to liver^direction=digestive organs to liver
kupffer cell^^hepatic cell^resident liver macrophage|hepatic macrophage;located in sinusoids|sinusoidal phagocyte^location=liver sinusoids
pancreatic acinar cell^^pancreatic cell^exocrine secretory cell|pancreatic exocrine cell;produces digestive enzymes|digestive enzyme synthesis^product=digestive enzymes
islets of langerhans^pancreatic islets^pancreatic structure^clusters of endocrine cells|endocrine cell clusters;secrete pancreatic hormones|produce insulin and glucagon^location=pancreas
sertoli cell^^reproductive cell^supports developing germ cells|supports spermatogenesis;forms blood-testis barrier|seminiferous tubule supporting cell^function=support developing sperm cells
leydig cell^^reproductive cell^interstitial testicular cell|testicular interstitium;produces testosterone|androgen secretion^product=testosterone
""")
infer=G.infer
