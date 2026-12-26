# SPDX-License-Identifier: Apache-2.0
"""R35 quantitative representative public verification on independent synthetic inputs."""
import importlib
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'benchmarks'/'mmlu-pro'),str(ROOT/'benchmarks'/'core-support')]
from mmlu_pro_proof import find_proof,verify_proof
from specialist_module import SpecialistCalculations

WAVES=('first','second','third','fourth','fifth')
REPRESENTATIVES=(
    ('sherman_morrison','poisson_binomial_exact'),
    ('floyd_warshall_positive','matrix_chain_parens'),
    ('conical_pendulum','polytropic_ideal_gas'),
    ('parallel_first_order_reactions','linear_island_biogeography'),
    ('labor_two_state_flows','bayesian_knowledge_tracing_step'),
)

def all_cases():
    result={}
    for wave in WAVES:
        cases=importlib.import_module('test_mmlu_r35q_'+wave).CASES
        if result.keys() & cases.keys():raise AssertionError('duplicate model identity')
        result.update(cases)
    return result

def natural(q):
    context,tail=q.split(': ',1)
    obs,goal=tail.split('. Find ',1)
    return 'Consider a '+context.lower()+' with '+' and '.join(clause.replace('=',' is ',1) for clause in obs.split(';'))+'. Calculate the '+goal

class R35QuantAudit(unittest.TestCase):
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
                        self.assertTrue(p.rule.startswith('r35_'+name+'_'),(name,p))
                        self.assertTrue(verify_proof(prompt,c,p),(name,p))
                        self.assertEqual(len(SpecialistCalculations().観測(prompt,c)),1)
    def test_all_models_cross_conflicts(self):
        data=all_cases()
        solvers={n:importlib.import_module('mmlu_r35q_'+n).infer for n in data}
        for owner,cs in data.items():
            for q,c in cs:
                with self.subTest(owner=owner,q=q):
                    self.assertEqual([(n,r[0]) for n,f in solvers.items() if (r:=f(q,c)) is not None],[(owner,0)])
if __name__=='__main__':unittest.main()
