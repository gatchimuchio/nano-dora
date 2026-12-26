# SPDX-License-Identifier: Apache-2.0
"""R36 quantitative representative public verification on independent synthetic inputs."""
import importlib
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'benchmarks'/'mmlu-pro'),str(ROOT/'benchmarks'/'core-support')]
from mmlu_pro_proof import find_proof,verify_proof
from specialist_module import SpecialistCalculations

WAVES=('first','second','third','fourth','fifth','sixth')
REPRESENTATIVES=(
    ('lu_two_pivots','fisher_exact_upper_tail'),
    ('astar_consistent_heuristic','token_bucket_packet_admission'),
    ('physical_pendulum_small_angle','capacitor_charge_sharing_loss'),
    ('lindemann_unimolecular_steady_state','three_marker_linkage_class_counts'),
    ('open_economy_keynesian_multiplier','discrete_newsvendor_salvage'),
    ('congeneric_one_factor_omega','stipulated_priority_claim_waterfall'),
)

def all_cases():
    result={}
    for wave in WAVES:
        cases=importlib.import_module('test_mmlu_r36q_'+wave).CASES
        if result.keys() & cases.keys():raise AssertionError('duplicate model identity')
        result.update(cases)
    return result

def natural(q):
    context,tail=q.split(': ',1)
    obs,goal=tail.split('. Find ',1)
    return 'Consider a '+context.lower()+' with '+' and '.join(clause.replace('=',' is ',1) for clause in obs.split(';'))+'. Calculate the '+goal

class R36QuantAudit(unittest.TestCase):
    def test_representatives_public(self):
        data=all_cases()
        for names in REPRESENTATIVES:
            for name in names:
                q,c=data[name][0]
                for prompt in (q,natural(q)):
                    with self.subTest(name=name,prompt=prompt):
                        p=find_proof(prompt,c)
                        self.assertIsNotNone(p,(name,prompt))
                        self.assertEqual(p.index,0,(name,p))
                        self.assertTrue(p.rule.startswith('r36_'+name+'_'),(name,p))
                        self.assertTrue(verify_proof(prompt,c,p),(name,p))
                        self.assertEqual(len(SpecialistCalculations().観測(prompt,c)),1)
    def test_all_models_cross_conflicts(self):
        data=all_cases()
        solvers={n:importlib.import_module('mmlu_r36q_'+n).infer for n in data}
        for owner,cs in data.items():
            for q,c in cs:
                with self.subTest(owner=owner,q=q):
                    self.assertEqual([(n,r[0]) for n,f in solvers.items() if (r:=f(q,c)) is not None],[(owner,0)])
if __name__=='__main__':unittest.main()
