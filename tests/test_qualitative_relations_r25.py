# SPDX-License-Identifier: Apache-2.0
"""Synthetic general-law checks; no live or historical benchmark items."""
import unittest
from itertools import permutations
from nanodora.pedigree_consistency_models import find_pedigree_consistency_models as ped
from nanodora.regulatory_feedback_models import find_regulatory_feedback_models as reg
from nanodora.competitive_binding_models import find_competitive_binding_models as bind
from nanodora.stereochemical_orientation_models import find_stereochemical_orientation_models as stereo

class QualitativeRelationsR25(unittest.TestCase):
    def check(self,f,q,cs,a):
        p=f(q,cs);self.assertEqual(len(p),1,(q,p,cs));i,*proof=p[0]
        self.assertEqual(cs[i],a,(q,p));self.assertEqual(f(q,cs[::-1]),((len(cs)-i-1,*proof),))
    def num(self,f,q,v):
        a=f'{v:.9g}';self.check(f,q,(f'{v+.23*max(abs(v),1):.9g}',a,f'{v-.33*max(abs(v),1):.9g}'),a)
    def test_pedigree(self):
        base='Assume a single-locus Mendelian trait, complete penetrance, no new mutations, and no phenocopies. '
        cs=('Autosomal dominant','Autosomal recessive','X-linked dominant','X-linked recessive','Mitochondrial','Y-linked')
        for body,ans in [('An affected father and an affected mother have an unaffected daughter',cs[0]),('An affected father and an affected mother have an unaffected son and an unaffected daughter',cs[0]),('An unaffected father and an unaffected mother have an affected daughter',cs[1]),('A is an unaffected woman. B is an unaffected man. C is an affected female. D is an unaffected male. A and B are the parents of C and D',cs[1])]:
            self.check(ped,base+body+'. Which mode of inheritance is uniquely consistent?',cs,ans)
        self.check(ped,base+'An affected father and an unaffected mother have an affected son. Which of the following inheritance patterns is incompatible with this pedigree?',('Autosomal dominant','Autosomal recessive','Mitochondrial'),'Mitochondrial')
        for body in ('An affected father and an unaffected mother have an affected son','An unaffected father and an unaffected mother have an affected son'):
            self.assertEqual(ped(base+body+'. Which mode of inheritance is uniquely consistent?',cs),())
        self.assertEqual(ped(base+'A is an affected woman. B is an unaffected man. A and B are the parents of A. Which mode of inheritance is uniquely consistent?',cs),())

    def test_feedback(self):
        cs=('Positive feedback','Negative feedback')
        for v,w in [('activates','activates'),('inhibits','inhibits'),('activates','inhibits'),('inhibits','activates')]:
            q=f'In a regulatory feedback loop: A {v} B. B {w} A. Is this feedback positive or negative?'
            self.check(reg,q,cs,cs[0 if v==w else 1])
        for v,w in [('stimulates','activates'),('inhibits','inhibits'),('stimulates','inhibits'),('inhibits','stimulates')]:
            for direction in ('increases','decreases'):
                sign=(1 if (v=='inhibits')==(w=='inhibits') else -1)*(1 if direction=='increases' else -1)
                q=f'Consider a regulatory pathway: A {v} B. B {w} C. With all other external inputs fixed, if A {direction}, what happens to C?'
                self.check(reg,q,('Increases','Decreases','Unchanged'),'Increases' if sign>0 else 'Decreases')
        q='Consider a regulatory pathway: A activates B. B inhibits C. A inhibits D. D activates C. With all other external inputs fixed, if A increases, what happens to C?'
        self.check(reg,q,('Increases','Decreases','Unchanged'),'Decreases')
        self.assertEqual(reg(q.replace('A inhibits D','A activates D'),('Increases','Decreases','Unchanged')),())
        self.assertEqual(reg(q.replace('With all other external inputs fixed, ',''),('Increases','Decreases','Unchanged')),())
        self.assertEqual(reg('In a regulatory feedback loop: A activates B. B activates A. B inhibits C. C activates B. Is this feedback positive or negative?',cs),())

    def test_competition(self):
        for a,b,k1,k2 in [(1,2,1,1),(3,5,2,4),(.1,1,2,.1),(4,2,2,.5)]:
            q=f'Single-site competitive binding model: ligands=A (free concentration={a} mM, Kd={k1} mM); B (free concentration={b} mM, Kd={k2} mM). Find '
            den=1+a/k1+b/k2
            self.num(bind,q+'occupancy by A.',a/k1/den)
            self.num(bind,q+'occupancy by B.',b/k2/den)
            self.num(bind,q+'unoccupied fraction.',1/den)
        for r,k,a,b in [(1,1,2,2),(.5,2,1,3),(3,.5,1,4)]:
            rt=r+r*a/(k+r)+r*b/(k+r)
            q=f'Mutually exclusive ligand binding model: ligands=A (total concentration={a} mM, Kd={k} mM); B (total concentration={b} mM, Kd={k} mM); total receptor concentration={rt:.12g} mM. Find '
            self.num(bind,q+'free receptor concentration in mM.',r)
            self.num(bind,q+'bound concentration of A in mM.',r*a/(k+r))
        for role in ('free concentration','dissociation constant'):
            for change in ('increases','decreases'):
                for target in ('A','B'):
                    q=f'Ligands A and B compete for the same single binding site on a receptor. At equilibrium, if the {role} of A {change} while all other free concentrations and binding constants remain fixed, what happens to occupancy by {target}?'
                    up=(1 if change=='increases' else -1)*(1 if target=='A' else -1)*(1 if role=='free concentration' else -1)>0
                    self.check(bind,q,('Increases','Decreases','Unchanged'),'Increases' if up else 'Decreases')
        q='Single-site competitive binding model: ligands=A (free concentration=1 mM, Kd=1 mM); B (total concentration=2 mM, Kd=1 mM). Find occupancy by B.'
        self.assertEqual(bind(q,('0.5','0.25','0.75')),())

    def test_orientation(self):
        # All Fischer label permutations: parity of reference configuration
        # top=1,right=2,bottom=3,left=4 is S; transpositions invert.
        for vals in permutations(range(1,5)):
            inv=sum(vals[i]>vals[j] for i in range(4) for j in range(i+1,4))
            q='A stereocenter is drawn as a Fischer projection. The CIP priorities are '+', '.join(f'{p}={i}' for p,i in zip(('top','right','bottom','left'),vals))+'. Assign its absolute configuration.'
            self.check(stereo,q,('R','S'),'R' if inv%2 else 'S')
        for d in ('clockwise','counterclockwise'):
            for v in ('away from','toward'):
                q=f'For a chiral center, CIP priorities 1, 2, and 3 run {d} with priority 4 pointing {v} the viewer. What is its configuration?'
                self.check(stereo,q,('R','S'),'R' if (d=='clockwise')==(v=='away from') else 'S')
        for d in ('same','opposite'):
            q=f'An alkene has higher-priority substituents on the two double-bond carbons on the {d} sides of the double bond. Assign its configuration.'
            self.check(stereo,q,('E','Z'),'Z' if d=='same' else 'E')
        for first,ash,second,bsh,ans in [('C','O,H,H','C','N,N,H','Group A'),('O','C','N','C,C','Group A'),('C','H,H,H','C','C,H,H','Group B'),('13C','H,H,H','12C','H,H,H','Group A')]:
            q=f'In a CIP priority comparison, group A attaches through {first} with attached atoms [{ash}]. Group B attaches through {second} with attached atoms [{bsh}]. Which group has higher CIP priority?'
            self.check(stereo,q,('Group A','Group B'),ans)
        for b,ans in [('R,S,R','Identical'),('S,R,S','Enantiomers'),('R,R,S','Diastereomers')]:
            q=f'Two stereoisomers have the same connectivity, the same correspondingly labelled stereocenters, and no internal symmetry. Isomer A has configurations [R,S,R]. Isomer B has configurations [{b}]. What is their stereochemical relationship?'
            self.check(stereo,q,('Enantiomers','Diastereomers','Identical'),ans)
        self.assertEqual(stereo('A stereocenter is drawn as a Fischer projection. The CIP priorities are top=1,right=2,bottom=3,left=3. Assign its absolute configuration.',('R','S')),())
        self.assertEqual(stereo('In a CIP priority comparison, group A attaches through C with attached atoms [O,H,H]. Group B attaches through C with attached atoms [O,H,H]. Which group has higher CIP priority?',('Group A','Group B')),())

if __name__=='__main__':unittest.main()
