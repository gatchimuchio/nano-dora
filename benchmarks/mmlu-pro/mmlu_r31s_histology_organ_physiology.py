# SPDX-License-Identifier: Apache-2.0
"""Histological tissue architecture and organ-function principles."""
from mmlu_r30s_common import make_graph
G=make_graph("histology_organ_physiology_r31","""
pseudostratified epithelium^^epithelial tissue^all cells contact basement membrane;nuclei appear at different heights^characteristic=apparent multilayer arrangement
goblet cell^^epithelial cell^unicellular mucus secreting epithelial gland;cup shaped apical cytoplasm filled with mucin^product=mucin
basement membrane^^tissue structure^specialized extracellular matrix beneath epithelium;anchors epithelial layer to underlying tissue^function=structural anchorage
areolar connective tissue^^connective tissue^loose network of fibers with ground substance;supports and surrounds organs and epithelia^function=flexible tissue support
dense regular connective tissue^^connective tissue^parallel bundles of collagen fibers;resists tension along one primary axis^characteristic=aligned collagen bundles
dense irregular connective tissue^^connective tissue^interwoven collagen fiber bundles;resists mechanical stress from multiple directions^characteristic=multidirectional collagen fibers
reticular connective tissue^^connective tissue^delicate branching mesh of reticular fibers;supports cells in lymphoid organs^function=internal organ framework
osteon^^bone microstructure^concentric lamellae organized around central canal;fundamental structural unit of compact bone^component=central canal
haversian canal^^bone structure^central canal inside osteon;contains blood vessels and nerves^component=blood vessels
volkmann canal^^bone structure^transverse or oblique canals;connect central canals with periosteal and medullary vessels^function=connect bone vascular channels
osteocyte lacuna^^bone microstructure^small space in mineralized bone matrix;houses mature osteocyte body^component=osteocyte
bone canaliculus^^bone microstructure^tiny channels radiating from lacunae;osteocyte processes communicate through channels^function=osteocyte communication
articular cartilage^^joint structure^hyaline cartilage covers opposing joint surfaces;reduces friction and distributes load^function=reduce joint friction
synovial membrane^^joint structure^lines inner surface of joint capsule;produces components of synovial fluid^product=synovial fluid
synovial fluid^^joint material^viscous lubricant within synovial cavity;nourishes avascular articular cartilage^function=joint lubrication
bursa^^musculoskeletal structure^small fluid-filled sac between moving tissues;reduces friction at contact surfaces^function=reduce tissue friction
tendon sheath^^musculoskeletal structure^synovial covering surrounds tendon at narrow passage;permits tendon gliding^function=reduce tendon friction
""")
infer=G.infer
