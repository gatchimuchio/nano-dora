# SPDX-License-Identifier: Apache-2.0
from test_mmlu_r31q_first import QuantCases
from mmlu_r31q_contingency_effect import infer as contingency
from mmlu_r31q_signal_detection import infer as signal
from mmlu_r31q_psychophysical_scaling import infer as psych
from mmlu_r31q_equilibrium_species import infer as acid
from mmlu_r31q_electrochem_ideal import infer as electro
from mmlu_r31q_enzyme_inhibition import infer as enzyme
from mmlu_r31q_statistical_resampling import infer as resample
from mmlu_r31q_population_age import infer as leslie
from mmlu_r31q_health_standardization import infer as health
from mmlu_r31q_hydrological_budget import infer as hydro
from mmlu_r31q_bloom_filter import infer as bloom

class FourthQuantWave(QuantCases):
    def test_contingency(self):
        q="Pearson contingency table analysis of observed counts without continuity correction: observed count matrix=[[3,1],[1,3]]. Find "
        self.check(contingency,q+"Pearson chi squared statistic","2","4","1")
        self.check(contingency,q+"degrees of freedom","1","2","3")
        self.check(contingency,q+"Cramer's V","0.5","0.25","0.75")
        self.check(contingency,q+"expected count matrix under independence","[[2,2],[2,2]]","[[3,1],[1,3]]","[[1,1],[3,3]]")
        self.assertIsNone(contingency(q.replace("[3,1],[1,3]","[0,0],[1,3]")+"Pearson chi squared statistic",("2","0")))
    def test_signal(self):
        q="An equal variance Gaussian signal detection model has a hit rate of 90% and a false alarm rate of 10%. What is the "
        self.check(signal,q+"d prime sensitivity?","2.5631","1.2816","0")
        self.check(signal,q+"decision criterion c?","0","-1.2816","1")
        self.check(signal,q+"likelihood ratio criterion beta?","1","0","2")
        self.assertIsNone(signal(q.replace("90%","100%")+"d prime sensitivity?",("2.5631","10")))
    def test_psych(self):
        q="Weber law with a constant just noticeable difference fraction has a reference stimulus intensity of 10 and a reference just noticeable difference of 2 and a new stimulus intensity of 25. Find "
        self.check(psych,q+"Weber fraction","20%","25%","40%")
        self.check(psych,q+"new just noticeable difference","5","2","10")
        self.check(psych,"Natural logarithm form of Fechner psychophysical law: initial positive stimulus intensity=10;final positive stimulus intensity=20;sensation scale constant=2. Find signed change in sensation","1.3863","0.6931","2")
        self.check(psych,"Stevens power law with constant exponent and proportionality constant: initial positive stimulus intensity=2;final positive stimulus intensity=8;power law exponent=1/2. Find final to initial sensation magnitude ratio","2","4","8")
    def test_acid(self):
        q="Ideal dilute aqueous monoprotic acid conjugate base equilibrium with known pH and pKa: pH=5;acid pKa=4. Find "
        self.check(acid,q+"undissociated acid fraction","9.09%","90.91%","10%")
        self.check(acid,q+"conjugate base fraction","90.91%","9.09%","10%")
        self.check(acid,q+"conjugate base to undissociated acid concentration ratio","10","1/10","1")
        q="Ideal dilute monoprotic buffer ignoring solvent contribution to buffer capacity: pH=5;acid pKa=5;total analytical acid concentration in moles per liter=0.4. Find "
        self.check(acid,q+"undissociated acid concentration in moles per liter","0.2","0.4","0.1")
        self.check(acid,q+"acid pair buffer capacity in moles per liter per pH unit","0.23026","0.1","0.4")
    def test_electrochem(self):
        q="Ideal electrochemical cell at known temperature and reaction quotient using supplied constants: standard cell potential=1 V;number of electrons transferred per reaction=2;absolute temperature=300 K;dimensionless reaction quotient=1;gas constant in joules per mole kelvin=8;Faraday constant in coulombs per mole=96000. Find "
        self.check(electro,q+"cell potential","1 V","0 V","2 V")
        self.check(electro,q+"standard reaction Gibbs energy in joules per mole","-192000","192000","-96000")
        self.check(electro,q.replace("quotient=1","quotient=10")+"cell potential","0.971218 V","1.028782 V","0.900000 V")
        self.check(electro,q+"base ten logarithm of equilibrium constant","34.7436","80","-34.7436")
    def test_enzyme(self):
        q="Mixed reversible Michaelis Menten enzyme inhibition with specified alpha and alpha prime factors: uninhibited maximum rate=12;uninhibited Michaelis constant=2;substrate concentration in same units as Michaelis constant=4;alpha factor multiplying Michaelis term=2;alpha prime factor multiplying substrate term=3. Find "
        self.check(enzyme,q+"inhibited initial reaction rate","3","4","6")
        self.check(enzyme,q+"apparent maximum rate","4","6","12")
        self.check(enzyme,q+"apparent Michaelis constant","4/3","3","2")
    def test_resampling(self):
        q="Delete one jackknife resampling with one estimate for each omitted observation: full sample estimate=5;leave one out estimates in observation order=[4,5,6,5]. Find "
        self.check(resample,q+"estimated bias","0","1","-1")
        self.check(resample,q+"bias corrected estimate","5","4","6")
        self.check(resample,q+"jackknife variance estimate","1.5","2","0.5")
        self.check(resample,q+"jackknife standard error","1.2247","1.7321","0.7071")
        self.check(resample,q+"jackknife pseudo value vector","[8,5,2,5]","[4,5,6,5]","[2,5,8,5]")
        self.check(resample,"Bootstrap replicate empirical quantile by linear interpolation at zero based rank p times n minus one has bootstrap replicate estimates of [8,2,4,6] and a quantile probability of 25%. Find interpolated bootstrap quantile","3.5","2","4")
    def test_population(self):
        q="Discrete age structured Leslie population model with fertility in first row and survival on subdiagonal: Leslie projection matrix=[[1,2],[1/2,0]];initial age class population vector=[4,2];number of projection steps=2. Find "
        self.check(leslie,q+"final age class population vector","[12,4]","[8,2]","[4,2]")
        self.check(leslie,q+"final total population","16","10","6")
        self.check(leslie,q+"final to initial total population ratio","8/3","5/3","1")
        self.assertIsNone(leslie(q.replace("[1/2,0]","[3/2,0]")+"final total population",("16","18")))
    def test_health(self):
        q="Direct standardization of population incidence proportions across strata with common observation interval: stratum specific incidence proportions=[1/10,1/5];standard population stratum weight fractions=[1/4,3/4]. Find "
        self.check(health,q+"directly standardized incidence proportion","17.5%","15%","20%")
        self.check(health,q+"directly standardized incidence per thousand","175","150","200")
        q="Indirect standardization of aggregated disease counts across strata with common observation interval: study population counts by stratum=[100,200];reference incidence proportions by stratum=[1/10,1/5];observed total case count=75. Find "
        self.check(health,q+"expected total case count at reference rates","50","45","75")
        self.check(health,q+"standardized incidence ratio","1.5","2/3","1")
    def test_hydro(self):
        q="Catchment water balance with precipitation evapotranspiration runoff and upstream inflow as water depths: precipitation depth in millimeters=50;evapotranspiration depth in millimeters=20;outgoing runoff depth in millimeters=40;upstream inflow equivalent depth in millimeters=5. Find signed change in catchment storage depth in millimeters"
        self.check(hydro,q,"-5","5","15")
        self.check(hydro,"Rational method for peak runoff rate in a catchment under uniform design rainfall: catchment area in square kilometers=2;rainfall intensity in millimeters per hour=36;dimensionless runoff coefficient=50%. Find peak runoff rate in cubic meters per second","10","20","36")
        self.check(hydro,"Catchment storm total direct runoff with a constant volumetric runoff coefficient: catchment area in square kilometers=3;total storm rainfall depth in millimeters=10;dimensionless runoff coefficient=50%. Find direct runoff volume in cubic meters","15000","1500","30000")
    def test_bloom(self):
        q="Ideal Bloom filter with independent uniform hash placements and independent bit occupancy approximation: number of bits=2;number of inserted elements=1;number of hash functions=2. Find "
        self.check(bloom,q+"expected fraction of bits set","75%","50%","25%")
        self.check(bloom,q+"approximate false positive probability for a new element","56.25%","75%","25%")
        self.check(bloom,q+"expected number of set bits","1.5","1","2")
