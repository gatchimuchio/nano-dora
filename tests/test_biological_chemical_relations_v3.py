# SPDX-License-Identifier: Apache-2.0
"""Independent synthetic textbook observations, not benchmark items."""
import math
import unittest
from nanodora.coding_sequence_observation_models import find_coding_sequence_observation_models as seq
from nanodora.physiological_balance_models import find_physiological_balance_models as phys
from nanodora.metabolic_energy_models import find_metabolic_energy_models as met
from nanodora.organic_formula_transform_models import find_organic_formula_transform_models as org

class BiologicalChemicalRelationsV3(unittest.TestCase):
    def check(self,f,q,cs,ans):
        p=f(q,cs);self.assertEqual(len(p),1,(q,p,cs));i,*proof=p[0]
        self.assertEqual(cs[i],ans,(q,p));self.assertEqual(f(q,cs[::-1]),((len(cs)-1-i,*proof),))

    def num(self,f,q,v):
        a=f'{v:.9g}';cs=(f'{v+0.31*max(abs(v),1):.9g}',a,f'{v-0.27*max(abs(v),1):.9g}')
        self.check(f,q,cs,a)

    def test_strands_and_translation(self):
        cases=[('Consider a synthetic template DNA sequence: 3′-TACGGAATT-5′. What is the mRNA sequence written 5′ to 3′?',('AUGCCUUAA','UACGGAAUU','UUAAUCCGU'),'AUGCCUUAA'),
            ('Consider a synthetic template DNA sequence: 5′-TTAAGGCAT-3′. What is the mRNA sequence written 5′ to 3′?',('AUGCCUUAA','UACGGAAUU','UUAAUCCGU'),'AUGCCUUAA'),
            ('Given a coding DNA sequence: 3′-AATGGCAT-5′. Find the mRNA sequence.',('UACGGUAA','UACGGAAU','UACAAUGG'),'UACGGUAA'),
            ('Consider a synthetic coding DNA fragment: 5′-ATGCCGTAA-3′. What is the peptide sequence translated from the first codon?',('Met-Pro','Met-Gly','Leu-Pro'),'Met-Pro'),
            ('Consider a synthetic mRNA fragment: 5′-UUGGGUUGA-3′. What is the peptide sequence translated from the first codon?',('Leu-Gly','Met-Gly','Leu-Pro'),'Leu-Gly'),
            ('Given a synthetic DNA coding sequence: 5′-GCT-3′. Find the complementary DNA strand.',('AGC','CGA','GCT'),'AGC')]
        # Last syntactic subject ordering deliberately not in grammar; use
        # the declared conventional coding DNA label instead.
        cases[-1]=(cases[-1][0].replace('DNA coding','coding DNA'),*cases[-1][1:])
        for q,cs,ans in cases:self.check(seq,q,cs,ans)

    def test_mutations(self):
        cs=('Synonymous mutation','Missense mutation','Nonsense mutation','Stop-loss mutation','Frameshift mutation','In-frame insertion','In-frame deletion')
        for b,ans in [('ATGCCATAA',cs[0]),('ATGACGTAA',cs[1]),('ATGTAGTAA',cs[2]),('ATGCCGTCA',cs[3]),('ATGCCGGTAA',cs[4]),('ATGCCGAAATAA',cs[5]),('ATGTAA',cs[6])]:
            # Nonsense change must be a *single* base substitution. Use a
            # separate reference containing CAG, which is changed to TAG.
            a='ATGCAGTAA' if ans==cs[2] else 'ATGCCGTAA'
            q=f'A synthetic coding DNA fragment changes from 5′-{a}-3′ to 5′-{b}-3′. Both fragments are translated from the first codon using the standard genetic code. What type of mutation?'
            self.check(seq,q,cs,ans)
        for n in (3,4,5,6,11,12):
            end=15-n%3
            q=f'A synthetic coding transcript contains coding exons of lengths 12, {n}, {end} nucleotides. Coding exon 2 is skipped during splicing. What happens to the downstream reading frame?'
            self.check(seq,q,('Reading frame is preserved','Frameshift'),'Reading frame is preserved' if n%3==0 else 'Frameshift')

    def test_fick_renal(self):
        for a,v,f in ((8,5,4),(10,4,3),(7.5,6.5,7),(20,8,2)):
            q=f'A steady-state Fick principle model has arterial oxygen concentration of {a} mmol/L, venous oxygen concentration of {v} mmol/L, and blood flow of {f} L/min. '
            self.num(phys,q+'What is the oxygen consumption rate in mmol/min?',f*(a-v))
            self.num(phys,q+'What is oxygen extraction fraction?',(a-v)/a)
        for p,u,v in ((2,10,2),(5,12,3),(2.5,1,4)):
            q=f'A renal clearance model has plasma concentration of {p} mmol/L, urine concentration of {u} mmol/L, and urine flow of {v} mL/min. '
            self.num(phys,q+'What is renal clearance in mL/min?',u*v/p)
        q='A freely filtered solute balance model has plasma concentration of 2 mmol/L, glomerular filtration rate of 100 mL/min, secretion rate of 0.02 mmol/min, and reabsorption rate of 0.04 mmol/min. '
        self.num(phys,q+'What is excretion rate in mmol/min?',.18)
        self.num(phys,q+'What is renal clearance in mL/min?',90)
        self.num(phys,q+'What is fractional excretion?',.9)
        self.num(phys,'A freely filtered solute balance model has renal clearance of 25 mL/min and glomerular filtration rate of 100 mL/min. What is fractional excretion?',.25)

    def test_ventilation_and_cardiac(self):
        for v,d,f in ((500,100,15),(400,120,20),(600,150,10)):
            q=f'An alveolar ventilation model has tidal volume of {v} mL, dead space volume of {d} mL and breathing rate of {f} 1/min. '
            self.num(phys,q+'Calculate alveolar ventilation in L/min.',(v-d)*f/1000)
            self.num(phys,q+'Calculate total ventilation in L/min.',v*f/1000)
            self.num(phys,q+'Calculate dead space fraction.',d/v)
        for ed,es,f in ((100,40,80),(120,70,60),(90,25,90)):
            q=f'A cardiac output model has end diastolic volume of {ed} mL, end systolic volume of {es} mL and heart rate of {f} 1/min. '
            self.num(phys,q+'Calculate cardiac output in L/min.',(ed-es)*f/1000)
            self.num(phys,q+'Calculate ejection fraction.',(ed-es)/ed)

    def test_hill_coupling(self):
        for l,k,n in ((2,1,2),(5,3,1),(2,5,4),(3,3,3)):
            q=f'A Hill binding model has free ligand concentration of {l} mM, half saturation concentration of {k} mM and Hill coefficient of {n}. '
            self.num(met,q+'Find fractional occupancy.',l**n/(l**n+k**n))
        self.num(met,'A Hill binding model has fractional occupancy of 0.8, half saturation concentration of 1 mM and Hill coefficient of 2. Find free ligand concentration in mM.',2)
        for u,d,n in ((70,-35,3),(50,-30,2),(60,-40,2),(1,-.1,11)):
            q=f'A biochemical free-energy coupling model has target reaction free energy of {u} kJ/mol and driving reaction free energy of {d} kJ/mol. '
            self.num(met,q+'Find minimum number of driving reactions for negative free energy.',n)
            q=f'A biochemical free-energy coupling model has target reaction free energy of {u} kJ/mol, driving reaction free energy of {d} kJ/mol and driving reaction count of {n}. Find net coupled free energy in kJ/mol.'
            self.num(met,q,u+d*n)

    def test_gradients_and_atp(self):
        for source,dest,z,t,v in ((10,10,1,300,-100),(1,10,-1,310,50),(10,1,2,298,10),(2,8,0,300,0)):
            q=f'An ideal electrochemical transport model has source concentration of {source} mM, destination concentration of {dest} mM, charge number of {z}, temperature of {t} K and destination minus source potential of {v} mV. '
            chem=8.31446261815324*t*math.log(dest/source)/1000;elect=96485.33212*z*v/1e6
            self.num(met,q+'Calculate net transport free energy in kJ/mol.',chem+elect)
            self.num(met,q+'Calculate chemical contribution in kJ/mol.',chem)
            self.num(met,q+'Calculate electrical contribution in kJ/mol.',elect)
        for a,n,f,pn,pf,c in ((4,6,2,2.5,1.5,2),(3,5,1,2,1,3),(1,4,3,3,2,1)):
            q=f'An explicit metabolic ATP accounting model has direct ATP yield per substrate of {a}, NADH yield per substrate of {n}, FADH2 yield per substrate of {f}, ATP yield per NADH of {pn}, ATP yield per FADH2 of {pf} and ATP investment per substrate of {c}. '
            self.num(met,q+'Find net ATP yield.',a+n*pn+f*pf-c)
            self.num(met,q+'Find oxidative ATP yield.',n*pn+f*pf)

    def test_organic_formula(self):
        for fo,d in [('C7H8O',4),('C6H12O2',1),('C4H7Cl',1),('C5H9NO',2),('C8H18',0)]:
            self.num(org,f'A neutral closed-shell organic molecule has the molecular formula {fo}. What is the degree of unsaturation?',d)
        for fo,conv,ans in [('C8H16O2','2 secondary alcohol to ketone','C8H12O2'),('C6H10O2','1 aldehyde to primary alcohol; 1 ketone to secondary alcohol','C6H14O2'),('C5H12O','1 primary alcohol to carboxylic acid','C5H10O2'),('C4H8','1 alkene to alcohol by hydration','C4H10O')]:
            q=f'An organic molecule has molecular formula {fo}. It undergoes the following ideal independent conversions: {conv}. No other changes occur. What is the final molecular formula?'
            self.check(org,q,(ans,fo,'C11H20O3'),ans)
        for terms,ans in [('4 single bonds to H',-4),('1 double bond to O, 1 single bond to H, 1 single bond to C',1),('2 double bonds to O',4),('4 single bonds to C',0),('1 triple bond to N, 1 single bond to C',3)]:
            self.num(org,f'A neutral carbon atom has bonds: {terms}. Find its oxidation state.',ans)
        for cat,mode,ans in [('primary','mild','An aldehyde'),('primary','complete','A carboxylic acid'),('secondary','mild','A ketone'),('tertiary','mild','No ordinary carbonyl-forming oxidation')]:
            self.check(org,f'A {cat} alcohol undergoes {mode} oxidation without carbon-carbon bond cleavage. What is the expected product class?',('An aldehyde','A carboxylic acid','A ketone','No ordinary carbonyl-forming oxidation'),ans)

    def test_ambiguous_rejected(self):
        cases=[(seq,'Consider a synthetic coding DNA fragment: 5′-ATGCCGTAA-3′. What is the peptide sequence?'),
          (seq,'A synthetic coding DNA fragment changes from 5′-ATGCCGTAA-3′ to 5′-TTTACGTAA-3′. Both fragments are translated from the first codon using the standard genetic code. What type of mutation?'),
          (seq,'A synthetic coding transcript contains coding exons of lengths 12, 6, 12 nucleotides. Coding exon 1 is skipped during splicing. What happens to the downstream reading frame?'),
          (phys,'A cardiac output model has end diastolic volume of 100 mL, end systolic volume of 120 mL and heart rate of 80 1/min. Calculate cardiac output in L/min.'),
          (phys,'A renal clearance model has renal clearance of 10 mL/min, glomerular filtration rate of 100 mL/min. What is fractional excretion?'),
          (phys,'An alveolar ventilation model has tidal volume of 500 mL, dead space volume of 100 mL and breathing rate of 15 1/min, and total ventilation of 8 L/min. Calculate alveolar ventilation in L/min.'),
          (met,'A Hill binding model has free ligand concentration of 2 mM, half saturation concentration of 1 mM and Hill coefficient of -2. Find fractional occupancy.'),
          (met,'A biochemical free-energy coupling model has target reaction free energy of 70 kJ/mol, driving reaction free energy of 35 kJ/mol. Find minimum number of driving reactions for negative free energy.'),
          (met,'An ideal electrochemical transport model has source concentration of 10 mM, destination concentration of 0 mM, charge number of 1, temperature of 300 K and destination minus source potential of -100 mV. Calculate net transport free energy in kJ/mol.'),
          (org,'An organic molecule has molecular formula C8H16O. It undergoes the following ideal independent conversions: 2 secondary alcohol to ketone. No other changes occur. What is the final molecular formula?'),
          (org,'A neutral carbon atom has bonds: 2 single bonds to H. Find its oxidation state.')]
        for f,q in cases:self.assertEqual(f(q,('0','1','2')),(),q)

if __name__=='__main__':unittest.main()
