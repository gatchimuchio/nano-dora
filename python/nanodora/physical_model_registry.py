# SPDX-License-Identifier: Apache-2.0
"""Read-only collection of existing scalar models for compositional proofs."""
from .scientific_prose_adapter import _MODELS
from .advanced_dynamics_models import MODELS as _DYNAMICS
from .electromagnetic_material_models import MODELS as _MATERIAL

from .engineering_system_models import MODELS as _ENGINEERING
from .scientific_scalar_models_r28 import MODELS as _SCIENCE_R28

SCALAR_MODELS=(*_MODELS,*_DYNAMICS,*_MATERIAL)
# Supplemental registry used only after all prior scientific routes.
EXTENDED_SCALAR_MODELS=(*SCALAR_MODELS,*_ENGINEERING,*_SCIENCE_R28)

# R29 readers retain the original r28 registry for established proofs.
from .scientific_scalar_models_r29 import MODELS as _SCIENCE_R29
EXTENDED_SCALAR_MODELS_R29=(*EXTENDED_SCALAR_MODELS,*_SCIENCE_R29)
