# SPDX-License-Identifier: Apache-2.0
"""Independent synthetic observations; no benchmark items or diagnostics."""
import math
import unittest
from fractions import Fraction

from nanodora.chemical_network_models import find_chemical_network_models as net
from nanodora.solution_speciation_models import find_solution_speciation_models as bind
from nanodora.spectral_matrix_models import find_spectral_matrix_models as spec
from nanodora.population_matrix_models import find_population_matrix_models as pop
from nanodora.biostatistical_observation_models import find_biostatistical_observation_models as stat
from nanodora.electronic_configuration_models import find_electronic_configuration_models as elec

class BulkBiochemicalTests(unittest.TestCase):
    def check(self,f,q,cs,ans):
        p=f(q,cs)
        self.assertEqual(len(p),1,(q,p,cs,ans))
        i,*proof=p[0]
        self.assertEqual(cs[i],ans,(q,p))
        self.assertEqual(f(q,cs[::-1]),((len(cs)-i-1,*proof),),q)
        return p[0]

    def numeric(self,f,q,v,unit=''):
        ans=f'{float(v):.9g}'+unit
        cs=(f'{float(v)+0.23*max(abs(float(v)),1):.9g}'+unit,ans,f'{float(v)-0.43*max(abs(float(v)),1):.9g}'+unit)
        return self.check(f,q,cs,ans)

    def test_network_transient_and_steady(self):
        # A -> B -> C, same first-order rate: analytic Erlang solution.
        for k,t in ((0.2,2),(0.5,2),(1.7,.1),(0.3,8)):
            q=f'Closed first-order reaction network: transitions=A -> B: {k} s^-1, B -> C: {k} s^-1; initial concentrations=A=1 M, B=0 M, C=0 M; time={t} s. Find '
            self.numeric(net,q+'concentration of B in M.',k*t*math.exp(-k*t),' M')
            self.numeric(net,q+'fraction of C.',1-math.exp(-k*t)*(1+k*t))
            self.numeric(net,q+'flux B -> C.',k*k*t*math.exp(-k*t),' M/s')
        for k,l in ((2,1),(3,4),(12,.5),(.1,.2)):
            q=f'Closed first-order reaction network: transitions=A -> B: {k} s^-1, B -> A: {l} s^-1; initial concentrations=A=0.1 M, B=0.2 M. Find '
            self.numeric(net,q+'stationary fraction of B.',k/(k+l))
            self.numeric(net,q+'stationary concentration of A in M.',.3*l/(k+l),' M')

    def test_binding(self):
        for n in (1,2,3,5,9):
            q=f'Sequential ligand binding system: total metal concentration=0.01 M; free ligand concentration=0.1 M; stepwise formation constants={",".join(["10"]*n)}. Find '
            self.numeric(bind,q+f'fraction of ML{n}.',1/(n+1))
            self.numeric(bind,q+'average occupancy.',n/2)
            self.numeric(bind,q+'total ligand concentration in M.',.1+.01*n/2,' M')
        # Finite ligand (metal depletion), independently solve quadratic 1:1.
        for k,m,l in ((20,.01,.06),(10,.1,.2),(200,.02,.03),(1,.1,.02)):
            x=(-(1+k*m-k*l)+math.sqrt((1+k*m-k*l)**2+4*k*l))/(2*k)
            q=f'Sequential ligand binding system: total metal concentration={m} M; total ligand concentration={l} M; cumulative formation constants={k}. Find '
            self.numeric(bind,q+'free ligand concentration in M.',x,' M')
            self.numeric(bind,q+'fraction of bound metal.',k*x/(1+k*x))
        for c in (.1,.2,.07):
            q=f'Ionic mixture: ions=Na(+1): {c} M, Ca(+2): {c} M, Cl(-1): {3*c:.8g} M. Find '
            self.numeric(bind,q+'ionic strength in M.',4*c,' M')
            self.numeric(bind,q+'total ion concentration in M.',5*c,' M')

    def test_spectra(self):
        for x,y in ((.001,.002),(.003,.0008),(.0004,.0011)):
            a,b,c=100*x+200*y,300*x+100*y,40*x+250*y
            q=f'Beer-Lambert mixture: extinction coefficient matrix=[100,200;300,100;40,250] M^-1 cm^-1; absorbances={a:.12g},{b:.12g},{c:.12g}; path length=1 cm; components=A,B. Find '
            self.numeric(spec,q+'concentration of B in M.',y,' M')
            self.numeric(spec,q+'mole fraction of A.',x/(x+y))
        for n,p in ((2,.25),(4,.2),(5,.1),(7,.3)):
            q=f'Independent isotope groups: groups={n} atoms (mass shift=2 Da, heavy probability={p}); 1 atom (shift=1, abundance=0.5). Find '
            self.numeric(spec,q+'probability of M+2.',.5*math.comb(n,1)*p*(1-p)**(n-1))
            self.numeric(spec,q+'ratio M+2 to M.',n*p/(1-p))
            self.numeric(spec,q+'number of populated peaks.',2*(n+1))
        q='First-order NMR spin splitting: coupling groups=2 equivalent protons (J=4 Hz); 1 equivalent proton (J=8 Hz). Find '
        self.check(spec,q+'number of distinct lines.',('5','6','4'),'5')
        self.check(spec,q+'multiplet width.',('16 Hz','12 Hz','8 Hz'),'16 Hz')
        self.numeric(spec,q+'central line relative intensity.',.25)

    def test_population(self):
        q='Stage-structured population model: projection matrix=[0,2;0.5,0.5]; initial population=[100,40]; steps=2; stages=juvenile,adult. Find '
        self.numeric(pop,q+'total population.',215)
        self.numeric(pop,q+'population in stage adult.',75)
        self.numeric(pop,q+'population growth factor.',215/140)
        for p,qx in ((.5,.25),(.2,.3),(.7,.6)):
            q=f'Finite biological Markov chain: transition matrix=[{1-p:.8g},{p};{qx},{1-qx:.8g}]; states=A,B. Find '
            self.numeric(pop,q+'stationary probability of B.',p/(p+qx))
            self.numeric(pop,q+'expected steps from A to hit B.',1/p)
        q='Finite biological Markov chain: transition matrix=[0.6,0.4;0.5,0.5]; states=A,B; initial distribution=1,0; steps=2. Find probability of B.'
        self.numeric(pop,q,.44)
        q='Two-allele migration model: allele frequencies=0.2,0.8; migration matrix=[0.75,0.25;0.25,0.75]; inbreeding coefficients=0.2,0.0. Find '
        self.numeric(pop,q+'heterozygosity in deme 1.',.364)
        self.numeric(pop,q+'frequency of AA in deme 1.',.35**2+.2*.35*.65)
        self.numeric(pop,q+'frequency of aa in deme 1.',.65**2+.2*.35*.65)

    def test_biostatistics(self):
        for tp,fn,fp,tn in ((22,8,3,67),(2,5,7,9),(100,20,15,30)):
            q=f'Diagnostic contingency table: counts=TP={tp}, FN={fn}, FP={fp}, TN={tn}. Find '
            self.numeric(stat,q+'positive predictive value.',tp/(tp+fp))
            self.numeric(stat,q+'specificity.',tn/(tn+fp))
            self.numeric(stat,q+'negative likelihood ratio.',(fn/(tp+fn))/(tn/(fp+tn)))
        q='Cohort risk table: exposed events=3; exposed nonevents=97; unexposed events=7; unexposed nonevents=93. Find '
        self.numeric(stat,q+'number needed to treat.',25)
        self.numeric(stat,q+'relative risk.',3/7)
        self.numeric(stat,q+'odds ratio.',3*93/(97*7))
        q='Stratified cohort outcome tables: strata=[2,8,4,6;5,5,1,9]. Find '
        self.numeric(stat,q+'mantel-haenszel odds ratio.',(2*6/20+5*9/20)/(8*4/20+5*1/20))
        self.numeric(stat,q+'crude risk ratio.',7/5)
        q='Fixed-margin two-by-two table: table=[1,3;3,1]. Find '
        self.numeric(stat,q+'two-sided p-value.',34/70)
        self.numeric(stat,q+'observed table probability.',16/70)
        self.numeric(stat,q+'lower tail p-value.',17/70)
        q='Kaplan-Meier survival table: at-risk counts=10,6,4; event counts=3,1,2; censor counts=1,1,0; times=1,2,3. Find '
        self.numeric(stat,q+'survival probability at time 3.',7/24)
        self.numeric(stat,q+'median survival time.',3)
        self.numeric(stat,q+'Nelson-Aalen cumulative hazard at time 3.',29/30)

    def test_electronic_structure(self):
        # Explicitly listed ideal high-spin and low-spin results d0..d10.
        for spin,unpaired in (('high-spin',[0,1,2,3,4,5,4,3,2,1,0]),('low-spin',[0,1,2,3,2,1,0,1,2,1,0])):
            for d,u in enumerate(unpaired):
                q=f'Ideal crystal-field configuration: geometry=octahedral; spin limit={spin}; d electrons={d}. Find '
                self.numeric(elec,q+'number of unpaired electrons.',u)
                self.numeric(elec,q+'spin multiplicity.',u+1)
        q='Ideal crystal-field configuration: geometry=octahedral; spin limit=low-spin; d electrons=6. Find cfse in delta units.'
        self.numeric(elec,q,-2.4)
        q='Ionic electron-count coordination model: metal group=8; complex charge=-1; ligands=2 ligands (charge=-1, donation=2, denticity=1); 4 ligands (charge=0, donation=2, denticity=1). Find '
        for target,value in [('valence electron count',19),('oxidation state of metal',1),('coordination number',6),('metal d electron count',7)]:self.numeric(elec,q+target+'.',value)
        q='Lewis electron bookkeeping: valence electrons=5; nonbonding electrons=2; bond orders=1,1,2. Find '
        self.numeric(elec,q+'formal charge.',-1)
        self.numeric(elec,q+'electron count around atom.',10)
        q='Explicit molecular orbital levels: electron count=7; levels=1 bonding orbital; 2 bonding orbitals; 2 antibonding orbitals. Find '
        self.numeric(elec,q+'bond order.',2.5)
        self.numeric(elec,q+'unpaired electrons.',1)

    def test_rejected_inconsistent_or_ambiguous(self):
        cases=[(net,'Closed first-order reaction network: transitions=A -> B: -0.5 s^-1; initial concentrations=A=1 M, B=0 M; time=2 s. Find fraction of B.'),
               (net,'Closed first-order reaction network: transitions=A -> B: 0.5 s^-1; initial concentrations=A=1 M, B=0 M,C=0 M. Find stationary fraction of B.'),
               (bind,'Sequential ligand binding system: total metal concentration=0.01 M; total ligand concentration=0.1 M; free ligand concentration=0.1 M; stepwise formation constants=10. Find fraction of ML1.'),
               (spec,'Beer-Lambert mixture: extinction coefficient matrix=[100,200;100,200] M^-1 cm^-1; absorbances=0.5,0.7; path length=1 cm. Find concentration of 1 in M.'),
               (spec,'Independent isotope groups: groups=2 atoms (mass shift=2 Da, heavy probability=125%). Find probability of M+2.'),
               (pop,'Finite biological Markov chain: transition matrix=[1,1;0.5,0.5]; states=A,B. Find stationary probability of B.'),
               (pop,'Finite biological Markov chain: transition matrix=[1,0;0,1]; states=A,B. Find stationary probability of B.'),
               (pop,'Stage-structured population model: projection matrix=[0,-2;0.5,0.5]; initial population=[100,40]; steps=2. Find total population.'),
               (stat,'Diagnostic contingency table: counts=TP=22, FN=8, FP=3. Find positive predictive value.'),
               (stat,'Kaplan-Meier survival table: at-risk counts=10,7,4; event counts=3,1,2; censor counts=1,1,0; times=1,2,3. Find survival probability at time 3.'),
               (elec,'Ideal crystal-field configuration: geometry=octahedral; spin limit=high-spin; d electrons=12. Find number of unpaired electrons.'),
               (elec,'Explicit molecular orbital levels: electron count=13; levels=1 bonding orbital; 2 antibonding orbitals. Find bond order.')]
        for f,q in cases:self.assertEqual(f(q,('0','1','2')),(),q)
        q='Ideal crystal-field configuration: geometry=octahedral; spin limit=high-spin; d electrons=6. Find number of unpaired electrons.'
        self.assertEqual(elec(q,('4','4.0','2')),())
        self.assertEqual(elec(q.replace('d electrons=6','d electrons=6; d electrons=4'),('4','2','0')),())

if __name__=='__main__':unittest.main()
