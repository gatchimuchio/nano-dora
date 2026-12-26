# SPDX-License-Identifier: Apache-2.0
"""Synthetic independent-law and ambiguity tests; no benchmark material."""
import itertools
import math
import unittest
from nanodora.life_history_models import find_life_history_models as life
from nanodora.independent_locus_models import find_independent_locus_models as loci
from nanodora.multi_ion_potential_models import find_multi_ion_potential_models as ion
from nanodora.relative_rate_inference_models import find_relative_rate_inference_models as rate
from nanodora.reaction_energy_landscape_models import find_reaction_energy_landscape_models as energy
from nanodora.chemical_model_input import R_GAS,FARADAY
from nanodora.ampholyte_charge_models import find_ampholyte_charge_models as charge


class ExtendedBioR26(unittest.TestCase):
    def pick(self,f,q,cs,ans):
        p=f(q,cs);self.assertEqual(len(p),1,(q,cs,p));idx,*proof=p[0]
        self.assertEqual(cs[idx],ans,(q,p));self.assertEqual(f(q,cs[::-1]),((len(cs)-1-idx,*proof),))

    def num(self,f,q,v):
        a=f'{v:.10g}';self.pick(f,q,(a,f'{v+max(abs(v),1)*.53:.10g}',f'{v-max(abs(v),1)*.81:.10g}'),a)

    def test_life(self):
        for l,m in ((.5,4),(.25,4),(.2,10),(.75,2)):
            q=f'Cohort life table: ages=[0,2], survivorship=[1,{l}], fecundity=[0,{m}]. Find '
            self.num(life,q+'net reproductive rate.',l*m)
            self.num(life,q+'generation time.',2)
            self.num(life,q+'intrinsic growth rate.',math.log(l*m)/2)
            self.num(life,q+'conditional survival probability from age 0 to age 2.',l)
        bad='Cohort life table: ages=[0,1,2], survivorship=[1,0.5,0.6], fecundity=[0,2,3]. Find generation time.'
        self.assertEqual(life(bad,('1','2','3')),())

    def test_community(self):
        for c in ((1,1),(5,5,0),(1,2,3),(4,5,6,7)):
            q=f'Community abundance model: species counts={list(c)}. Find '
            n=sum(c);p=[x/n for x in c if x];h=-sum(x*math.log(x) for x in p);d=sum(x*x for x in p)
            for label,v in [('species richness',len(p)),('simpson concentration',d),('gini-simpson diversity',1-d),('inverse simpson diversity',1/d),('shannon diversity',h),('effective number of species of order 1',math.exp(h)),('pielou evenness',h/math.log(len(p))),('probability that two individuals sampled without replacement belong to different species',1-sum(x*(x-1) for x in c)/(n*(n-1)))]:
                self.num(life,q+label+'.',v)
        q='Community dissimilarity model: community a counts=[1,0,2], community b counts=[0,3,2]. Find '
        self.num(life,q+'jaccard similarity.',1/3)
        self.num(life,q+'jaccard dissimilarity.',2/3)
        self.num(life,q+'bray-curtis dissimilarity.',.5)
        self.num(life,q+'sorensen similarity.',.5)
        for a,b,key in [('benefits','benefits','mutualism'),('benefits','has no net effect on','commensalism'),('harms','harms','competition'),('has no net effect on','harms','amensalism')]:
            self.pick(life,f'A and B interact. The interaction {a} A and {b} B. What is the ecological interaction?',('mutualism','commensalism','competition','amensalism'),key)

    def test_loci(self):
        pre='Independent assortment model: parent 1 genotypes=Aa Bb Cc, parent 2 genotypes=Aa Bb Cc.'
        for cond,v in [('A_ and B_ and C_',27/64),('A_ or B_',15/16),('aa and bb',1/16),('Aa and Bb or aa and bb',5/16),('A_ and bb or A_ and B_',.75)]:
            self.num(loci,pre+f' Phenotype condition={cond}. Find phenotype probability.',v)
        self.num(loci,pre+' Phenotype condition=A_ and B_. Given condition=A_. Find conditional phenotype probability.',.75)
        self.num(loci,pre+' Find probability of genotype AA Bb.',1/8)
        self.assertEqual(loci(pre+' Phenotype condition=D_. Find phenotype probability.',('0','0.5')),())
        for p,ans in [('wild-type','different genes'),('mutant','same gene')]:
            q=f'In an ideal recessive complementation model with no intragenic complementation or dominant-negative effects. Mutants A and B have the same recessive phenotype. Their trans-heterozygote has the {p} phenotype. Are the mutations in the same or different genes?'
            self.pick(loci,q,('same gene','different genes'),ans)

    def test_ion(self):
        for a,b,c,d,k in [(2,4,6,8,1),(20,10,10,50,.1),(1,4,100,5,4)]:
            q=f'Ideal monovalent Goldman membrane model: temperature=300 K; ions=A (charge=1, inside={a} mM, outside={b} mM, relative permeability=1); B (charge=-1, inside={c} mM, outside={d} mM, relative permeability={k}). Find '
            rat=(b+k*c)/(a+k*d)
            self.num(ion,q+'weighted concentration ratio.',rat)
            self.num(ion,q+'membrane potential in V.',R_GAS*300/FARADAY*math.log(rat))
        for typ,d in itertools.product(('cation','anion'),('higher than','lower than','equal to')):
            q=f'For a passive ion channel model: the ion is a {typ}. The inside-relative-to-outside membrane potential is {d} the equilibrium potential. What is the initial net direction of ion movement?'
            ans='no net flow' if d=='equal to' else 'outward' if (typ=='cation')==(d=='higher than') else 'inward'
            self.pick(ion,q,('no net flow','outward','inward'),ans)

    def test_rate(self):
        for a,b in ((2,1),(0,2),(-1,1),(.5,1.5)):
            r1=4**a;r2=4**b;r3=(4**a)*(4**b)
            q=f'Relative initial rate power law model: reactant labels=[A,B]; concentration ratio rows=[4,1;1,4;4,4]; rate ratios=[{r1:g},{r2:g},{r3:g}]. Find '
            self.num(rate,q+'order in A.',a)
            self.num(rate,q+'order in B.',b)
            self.num(rate,q+'overall order.',a+b)
        q='Relative initial rate power law model: reactant labels=[A,B]; concentration ratio rows=[4,1;1,4]; rate ratios=[16,4]; prediction ratios=[2,3]. Find predicted rate ratio.'
        self.num(rate,q,12)
        bad='Relative initial rate power law model: reactant labels=[A,B]; concentration ratio rows=[4,4;2,2]; rate ratios=[16,4]. Find order in A.'
        self.assertEqual(rate(bad,('1','2','3')),())

    def test_charge(self):
        for a,b in [(2,10),(4,8),(6,6)]:
            q=f'Independent ampholyte titration model: acidic site pKa values=[{a}]; basic site pKa values=[{b}].'
            self.num(charge,q+' Find isoelectric point.',(a+b)/2)
            ph=(a+b)/2
            self.num(charge,q+f' pH={ph}. Find mean net charge.',0)
            self.num(charge,q+f' pH={a}. Find mean net charge.',1/(1+10**(a-b))-.5)
        q='Independent ampholyte titration model: acidic site pKa values=[4,4]; basic site pKa values=[8,8]. Find isoelectric point.'
        self.num(charge,q,6)
        bad='Independent ampholyte titration model: acidic site pKa values=[]; basic site pKa values=[8]. Find isoelectric point.'
        self.assertEqual(charge(bad,('0','8','14')),())
        for p,ans in [('above','negative'),('below','positive'),('equal to','zero')]:
            q=f'For an ideal ampholyte with monotonically decreasing mean charge, the pH is {p} its isoelectric point. What is the sign of its net charge?'
            self.pick(charge,q,('negative','positive','zero'),ans)

    def test_energy(self):
        for s0,s1,s2,t1,t2 in ((1,3,-1,5,7),(-2,0,1,2,3),(2,-3,-2,4,1)):
            q=f'Reaction energy landscape: state free energies=[{s0} kJ/mol,{s1} kJ/mol,{s2} kJ/mol]; transition state free energies=[{t1} kJ/mol,{t2} kJ/mol]. Find '
            for lab,v in [('net free energy change',s2-s0),('highest local forward activation barrier',max(t1-s0,t2-s1)),('reverse activation free energy of step 2',t2-s2),('free energy change of step 1',s1-s0)]:
                self.num(energy,q+lab+' in kJ/mol.',v)
            self.num(energy,q+'number of intermediates.',1)
        q='Two pathways A and B connect the same reactants and products at the same temperature. Pathway A has a higher activation free energy than pathway B. How do their equilibrium constants compare?'
        self.pick(energy,q,('A is larger','B is larger','equal'),'equal')


if __name__=='__main__':unittest.main()
