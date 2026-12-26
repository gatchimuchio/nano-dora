# SPDX-License-Identifier: Apache-2.0
"""Read-only collection of existing scalar models for compositional proofs."""
from .scientific_prose_adapter import _MODELS
from .advanced_dynamics_models import MODELS as _DYNAMICS
from .electromagnetic_material_models import MODELS as _MATERIAL

SCALAR_MODELS=(*_MODELS,*_DYNAMICS,*_MATERIAL)
