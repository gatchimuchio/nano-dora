# SPDX-License-Identifier: Apache-2.0
"""Synthetic tests for new independent models; no benchmark records."""
import unittest
from nanodora.phylogenetic_tree_models import find_phylogenetic_tree_models as tree
from nanodora.biological_state_logic_models import find_biological_state_logic_models as logic
from nanodora.hess_reaction_balance_models import find_hess_reaction_balance_models as hess
from nanodora.intermolecular_property_models import find_intermolecular_property_models as mol


class ConceptualScienceR27(unittest.TestCase):
    def pick(self,f,q,cs,ans):
        p=f(q,cs);self.assertEqual(len(p),1,(q,p,cs));i,*proof=p[0]
        self.assertEqual(cs[i],ans,(q,p));self.assertEqual(f(q,cs[::-1]),((len(cs)-1-i,*proof),))

    def num(self,f,q,x):
        a=f'{x:.10g}';self.pick(f,q,(a,f'{x+max(abs(x),1)*.51:.10g}',f'{x-max(abs(x),1)*.7:.10g}'),a)

    def test_phylogenies(self):
        q='Explicit rooted phylogenetic tree: tree=((A:1,B:2):3,(C:4,D:5):6). Find '
        self.pick(tree,q+'which taxon is the sister of A.',('B','C','D'),'B')
        self.pick(tree,q+'which set is monophyletic.',('A,C','B,D','A,B'),'A,B')
        self.num(tree,q+'patristic distance between A and B.',3)
        self.num(tree,q+'patristic distance between A and D.',15)
        self.num(tree,q+'number of edges on the path between B and C.',4)
        self.num(tree,q+'number of terminal descendants of the common ancestor of B and D.',4)
        q='Rooted phylogeny model: tree=((A,B),(C,D)); leaf character states='
        for states,v in [('A=0,B=0,C=1,D=1',1),('A=0,B=1,C=0,D=1',2),('A=0,B=0,C=0,D=0',0),('A=0,B=1,C=2,D=3',3)]:
            self.num(tree,q+states+'. Find Fitch parsimony score.',v)
        self.assertEqual(tree('Rooted phylogeny model: tree=(A,B,C). Find which taxon is the sister of A.',('B','C')),())
        self.assertEqual(tree('Rooted phylogeny model: tree=((A,B),(A,C)). Find which set is monophyletic.',('A,B','A,C')),())

    def test_logic(self):
        q='Abstract binary cellular state model: input states=X=1,Y=0; node rules=A=AND(X,Y); B=OR(A,X); C=NOT(B). Find '
        self.pick(logic,q+'state of A.',('0','1'),'0')
        self.pick(logic,q+'state of B.',('active','inactive'),'active')
        self.pick(logic,q+'state of C.',('active','inactive'),'inactive')
        q='Binary cell-state logic model: input states=X=?,Y=?; node rules=A=AND(X,Y); B=OR(X,Y); C=XOR(A,B). Find '
        self.num(logic,q+'fraction of all input combinations with state 1 of A.',.25)
        self.num(logic,q+'fraction of all input combinations with state 1 of B.',.75)
        self.num(logic,q+'fraction of all input combinations with state 1 of C.',.5)
        self.pick(logic,q+'is state 1 necessary for C.',('Yes','No'),'No')
        self.pick(logic,q+'is state 1 possible for C.',('Yes','No'),'Yes')
        q='Abstract phenotype logic model: input states=X=?,Y=?; node rules=A=AND(X,Y); B=OR(A,X); fixed node states=A=1. Find state of B.'
        self.pick(logic,q,('0','1'),'1')
        self.assertEqual(logic('Abstract phenotype logic model: input states=X=1; node rules=A=OR(X,B); B=NOT(A); fixed node states=A=0. Find state of B.',('0','1')),())

    def test_hess(self):
        for a,b in ((2,3),(-2,4),(4,-7),(0,4)):
            q=f'Stoichiometric Hess law model: species=[A,B,C]; reaction vectors=[-1,1,0;0,-1,1]; reaction energies=[{a} kJ/mol,{b} kJ/mol]; target vector=[-1,0,1]. Find target reaction energy in kJ/mol.'
            self.num(hess,q,a+b)
            self.num(hess,q.replace('target vector=[-1,0,1]','target vector=[2,0,-2]'),-2*(a+b))
        q='Standard state reaction energy balance model: species=[A,B,C]; reaction vectors=[-1,1,0;0,-1,1;-1,0,1]; reaction energies=[1 kJ/mol,3 kJ/mol,4 kJ/mol]; target vector=[-2,0,2]; energy kind=enthalpy. Find target standard enthalpy change in kJ/mol.'
        self.num(hess,q,8)
        self.assertEqual(hess(q.replace('4 kJ/mol','5 kJ/mol'),('8','10')),())
        self.assertEqual(hess(q.replace('energy kind=enthalpy','energy kind=gibbs free energy'),('8','10')),())
        self.assertEqual(hess(q.replace('target vector=[-2,0,2]','target vector=[-2,0,1]'),('8','10')),())

    def test_molecules(self):
        def entity(name,z,p,d,a):
            return f'{name} (charge={z}, permanent dipole={p}, accessible hydrogen bond donor={d}, accessible hydrogen bond acceptor={a})'
        props=[('A','positive','no','no','no'),('B','negative','no','no','no'),('C','neutral','yes','yes','no'),('D','neutral','yes','no','yes'),('E','neutral','no','no','no')]
        q='Molecular site compatibility model: particles='+'; '.join(entity(*v) for v in props)+'. Find which pair can exhibit '
        self.pick(mol,q+'opposite-charge attraction.',('A and B','A and C','C and D'),'A and B')
        self.pick(mol,q+'hydrogen bonding.',('A and B','A and C','C and D'),'C and D')
        self.pick(mol,q+'permanent dipole-dipole interaction.',('A and B','A and C','C and D'),'C and D')
        self.pick(mol,q+'ion-dipole interaction.',('A and B','A and C','C and D'),'A and C')
        self.assertEqual(mol(q+'dispersion interaction.',('A and B','A and C','C and D')),())
        self.assertEqual(mol(q+'ion-dipole interaction.',('A and B','A and C','B and D')),())

if __name__=='__main__':unittest.main()
