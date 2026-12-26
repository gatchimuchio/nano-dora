# SPDX-License-Identifier: Apache-2.0
"""Hydrostatic force balance determines immersion split with upper layer thickness and buoyancy allocation."""
from mmlu_r35q_support import *
def calc(A,H,rho,a,b,d,g):
    positive(A,H,rho,a,b,d,g)
    if a>=b:raise ValueError("stable stratification")
    x=(rho*H-a*d)/b
    if x<=0 or d+x>H:raise ValueError("block must bridge interface and free surface")
    return x,H-d-x,a*A*d*g,b*A*x*g,rho*A*H*g
MODELS=(model('vertical constant area floating block crossing two immiscible liquid layers',{'A':scalar('uniform block cross section square metres'),'H':scalar('block height metres'),'rho':scalar('block mean density kilograms per cubic metre'),'a':scalar('upper liquid density kilograms per cubic metre'),'b':scalar('lower liquid density kilograms per cubic metre'),'d':scalar('upper liquid layer thickness metres'),'g':scalar('gravitational acceleration metres per second squared')},'floating_block_layered_liquids','Hydrostatic force balance determines immersion split with upper layer thickness and buoyancy allocation.',calc,
(('immersion depth in lower liquid metres', 'number', False), ('height above free surface metres', 'number', False), ('buoyant force from upper liquid newtons', 'number', False), ('buoyant force from lower liquid newtons', 'number', False), ('total block weight newtons', 'number', False))),)
def infer(question,choices):return infer_models(question,choices,MODELS)
