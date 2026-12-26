# SPDX-License-Identifier: Apache-2.0
"""Natural-sentence synthetic checks for general qualitative relations."""
import unittest
from nanodora.qualitative_biochemical_models import find_qualitative_biochemical_models as bio
from nanodora.qualitative_equilibrium_models import find_qualitative_equilibrium_models as eq

class QualitativeBiochemicalEquilibriumTests(unittest.TestCase):
    directions=('Increases','Decreases','Unchanged')
    shifts=('Toward reactants','Toward products','No shift')
    def check(self,f,q,cs,ans):
        p=f(q,cs);self.assertEqual(len(p),1,(q,p));i,*proof=p[0]
        self.assertEqual(cs[i],ans,(q,p));self.assertEqual(f(q,cs[::-1]),((len(cs)-1-i,*proof),))

    def test_enzyme(self):
        types=('competitive','uncompetitive','pure noncompetitive')
        for typ,k,v in zip(types,('Increases','Decreases','Unchanged'),('Unchanged','Decreases','Decreases')):
            self.check(bio,f'In ideal Michaelis-Menten kinetics, what happens to the apparent Km under {typ} inhibition?',self.directions,k)
            self.check(bio,f'What happens to the apparent Vmax with {typ} inhibition relative to the uninhibited enzyme?',self.directions,v)
        self.check(bio,'What happens to the apparent Km under mixed inhibition?',('Increases','Depends on relative affinities','Decreases'),'Depends on relative affinities')
        self.check(bio,'What happens to the Vmax under mixed inhibition?',self.directions,'Decreases')
        cs=('Competitive inhibition','Uncompetitive inhibition','Pure noncompetitive inhibition','Mixed inhibition')
        for state,ans in [('Km increases and Vmax remains unchanged',cs[0]),('Km decreases and Vmax decreases by the same factor',cs[1]),('Km remains unchanged and Vmax decreases',cs[2]),('Km increases and Vmax decreases',cs[3]),('Km decreases and Vmax decreases by different factors',cs[3])]:
            q=f'An enzyme is studied with a reversible inhibitor. The {state}. What type of inhibition is this?'
            self.check(bio,q,cs,ans)
        q='An enzyme is studied with a reversible inhibitor. The Km decreases and Vmax decreases. What type of inhibition is this?'
        self.assertEqual(bio(q,cs),())

    def test_binding(self):
        for role,c,up in [('dissociation constant','free ligand concentration','Decreases'),('association constant','free ligand concentration','Increases'),('free ligand concentration','dissociation constant','Increases')]:
            for change,ans in [('increases',up),('decreases','Decreases' if up=='Increases' else 'Increases')]:
                q=f'For a single-site binding equilibrium, if the {role} {change} at constant {c}, what happens to fractional occupancy?'
                self.check(bio,q,self.directions,ans)
        self.assertEqual(bio('For a single-site binding equilibrium, if the dissociation constant increases at constant association constant, what happens to fractional occupancy?',self.directions),())

    def test_osmosis(self):
        cs=('From A to B','From B to A','No net flow')
        for d,sep,ans in [('higher','than',cs[1]),('lower','than',cs[0]),('the same','as',cs[2])]:
            q=f'Two compartments A and B are separated by a membrane that is permeable only to water. The effective osmolarity is {d} in A {sep} in B. At equal hydrostatic pressures, what is the initial net direction of water movement?'
            self.check(bio,q,cs,ans)
            self.assertEqual(bio(q.replace('At equal hydrostatic pressures, ',''),cs),())

    def test_volume(self):
        for l,r,n in [('A(g) + 2 B(g)','C(g)',-2),('2 A(g)','3 B(g)',1),('A(g) + B(g)','2 C(g)',0),('A(s) + 3 B(g)','2 C(g)',-1)]:
            q=f'Consider the ideal gas-phase equilibrium: {l} ⇌ {r}. At constant temperature, in which direction will the equilibrium shift if '
            self.check(eq,q+'the volume is decreased?',self.shifts,self.shifts[0 if n>0 else 1 if n<0 else 2])
            self.check(eq,q+'the volume is increased?',self.shifts,self.shifts[1 if n>0 else 0 if n<0 else 2])
            self.check(eq,q+'an inert gas is added at constant pressure?',self.shifts,self.shifts[1 if n>0 else 0 if n<0 else 2])
            self.check(eq,q+'an inert gas is added at constant volume?',self.shifts,self.shifts[2])
            self.check(eq,q+'a catalyst is added?',self.shifts,self.shifts[2])
        self.assertEqual(eq('Consider equilibrium: A(aq) ⇌ B(g). At constant temperature, in which direction will the equilibrium shift if the volume is decreased?',self.shifts),())
        self.assertEqual(eq('Consider equilibrium: A(g) ⇌ B(g). In which direction will the equilibrium shift if pressure increases?',self.shifts),())

    def test_activity_and_temperature(self):
        q='Consider equilibrium: A(s) + 2 B(g) ⇌ C(g). At constant temperature, in which direction will the equilibrium shift if '
        for species,change,ans in [('B','increased',self.shifts[1]),('B','decreased',self.shifts[0]),('C','increased',self.shifts[0]),('C','decreased',self.shifts[1])]:
            self.check(eq,q+f'the partial pressure of {species} is {change} while all other activities remain fixed?',self.shifts,ans)
        self.assertEqual(eq(q+'the partial pressure of b is increased while all other activities remain fixed?',self.shifts),())
        for h,change,ans in [('endothermic','increases','Increases'),('endothermic','decreases','Decreases'),('exothermic','increases','Decreases'),('exothermic','decreases','Increases')]:
            self.check(eq,f'For an {h} reversible reaction at equilibrium, what happens to the equilibrium constant if temperature {change}?',self.directions,ans)
        self.assertEqual(eq('For an exothermic reaction, in which direction will the equilibrium shift if temperature increases at fixed volume?',self.shifts),())

if __name__=='__main__':unittest.main()
