# SPDX-License-Identifier: Apache-2.0
"""Semiconductor carriers, junction behavior and electronic device structure."""
from mmlu_r30s_common import make_graph
G=make_graph("semiconductor_physics_r31","""
extrinsic semiconductor^^semiconductor class^intentional impurity doping|added donor or acceptor impurities;majority carriers from dopants|unequal equilibrium carrier populations^cause=doping
donor level^^semiconductor energy level^electron donation by dopant|donor impurity energy state;slightly below conduction band edge|near conduction band^location=near conduction band
acceptor level^^semiconductor energy level^accepts valence electron|acceptor impurity energy state;slightly above valence band edge|near valence band^location=near valence band
conduction band^^solid state energy band^energy states permitting electron transport|mobile electron states;above forbidden gap in semiconductor|upper band separated by energy gap^carrier=electrons
valence band^^solid state energy band^occupied bonding electron states|lower occupied electronic band;holes allow current after electron removal|hole transport below band gap^carrier=holes
direct band gap^^semiconductor energy structure^valence maximum and conduction minimum same momentum|band extrema at same wave vector;optical transition without momentum-changing phonon|direct radiative transition^characteristic=same wave vector band extrema
indirect band gap^^semiconductor energy structure^band extrema at distinct momentum|conduction minimum different wave vector;phonon assists momentum conservation|phonon-mediated optical transition^characteristic=different wave vector band extrema
carrier generation^^semiconductor process^electron promoted from valence to conduction band|electron excitation across gap;creates electron hole pair|paired charge carrier creation^product=electron hole pairs
carrier recombination^^semiconductor process^conduction electron fills hole|electron annihilates with hole;energy released during transition|radiative or nonradiative decay^effect=carrier population reduction
drift current^^carrier transport^electric field drives carriers|carrier motion due to field;mobility controls average drift speed|depends on carrier mobility^cause=electric field
diffusion current^^carrier transport^carrier concentration gradient|nonuniform carrier concentration;carriers move toward lower concentration|spreading down density gradient^cause=concentration gradient
carrier mobility^^transport property^drift velocity per electric field|drift velocity divided by field;scattering limits carrier response|affected by scattering^unit=square meters per volt second
depletion region^^junction structure^near junction mobile carriers removed|low mobile carrier density;fixed ionized dopant charge remains|uncompensated ionized impurities^component=ionized dopants
built in potential^^junction property^formed from charge separation at junction|equilibrium depletion electric field;balances drift and diffusion currents|opposes further carrier diffusion^cause=space charge separation
forward bias^^junction operation^p side electrically positive relative to n side|positive p terminal;depletion barrier lowered|reduces junction potential barrier^effect=increased majority carrier injection
reverse bias^^junction operation^p side electrically negative relative to n side|negative p terminal;depletion width grows|increases junction barrier^effect=depletion width increase
avalanche breakdown^^junction phenomenon^field accelerated carriers ionize atoms|impact ionization;carrier multiplication in reverse biased region|multiplication by collisions^cause=impact ionization
zener breakdown^^junction phenomenon^strong field across narrow depletion region|high electric field narrow junction;quantum tunneling across energy gap|band to band tunneling^cause=quantum tunneling
junction capacitance^^junction property^reverse biased depletion layer|depletion layer separates charge;capacitance changes with depletion width|voltage dependent depletion capacitance^cause=depletion charge storage
diffusion capacitance^^junction property^stored injected minority carriers|minority charge storage under forward bias;changes with forward voltage|charge varies with forward current^cause=minority carrier storage
minority carrier lifetime^^semiconductor property^excess carrier decay time|characteristic recombination time;describes injected minority carrier persistence|decay of excess concentration^unit=seconds
quasi fermi level^^semiconductor energy quantity^nonequilibrium carrier populations|carrier distribution under injection;separate chemical potentials for electrons and holes|separate carrier electrochemical potentials^characteristic=nonequilibrium effective chemical potential
p n junction^^semiconductor structure^interface between p doped and n doped regions|p type joins n type;depletion electric field forms|space charge region at boundary^component=depletion region
metal semiconductor contact^^electronic junction^interface of conductor and semiconductor|metal contacts semiconductor;barrier depends on work functions and surface states|energy alignment at interface^component=semiconductor
ohmic contact^^electronic junction^low resistance metal semiconductor interface|low contact resistance;approximately linear nonrectifying current voltage curve|bidirectional conduction^characteristic=nonrectifying current voltage relation
schottky barrier^^junction feature^energy barrier at metal semiconductor interface|rectifying metal semiconductor junction;majority carrier transport dominates|majority carrier conduction^location=metal semiconductor interface
varactor diode^^semiconductor device^reverse biased junction capacitance varies|voltage-controlled junction capacitance;used as tunable capacitor|frequency tuning^function=voltage controlled capacitance
pin diode^^semiconductor device^intrinsic layer between p and n regions|wide lightly doped middle region;depletion extends through intrinsic layer|wide depleted region^component=intrinsic layer
tunnel diode^^semiconductor device^very heavily doped p n junction|degenerately doped junction;negative differential resistance from tunneling|tunneling current characteristic^cause=quantum tunneling
solar photovoltaic cell^^semiconductor device^light creates electron hole pairs|photon absorption generates carriers;junction separates photogenerated carriers|photovoltaic voltage generation^function=convert light energy to electricity
phototransistor^^semiconductor device^light generated base current|optical carrier injection;transistor current gain amplifies optical response|collector current responds to light^function=light detection with current gain
enhancement mosfet^^field effect transistor class^channel induced by gate voltage|inversion channel forms under gate;normally off at zero gate bias|zero gate bias does not create conducting channel^characteristic=normally off
depletion mosfet^^field effect transistor class^pre-existing conductive channel|channel present without gate bias;gate voltage can deplete carriers|normally on at zero gate bias^characteristic=normally on
threshold voltage^^mos transistor parameter^gate voltage establishing inversion channel|onset of strong inversion;drain conduction begins above threshold in enhancement device|defines channel formation^unit=volts
channel length modulation^^mos transistor phenomenon^pinch off point moves with drain voltage|effective channel length decreases;output current rises in saturation|finite output resistance^effect=finite output resistance
body effect^^mos transistor phenomenon^source bulk voltage changes threshold|substrate bias affects threshold;depletion charge under gate changes|body bias alters inversion requirement^effect=threshold voltage variation
subthreshold conduction^^mos transistor phenomenon^gate bias below threshold|weak inversion operation;diffusive drain current persists|exponential current versus gate voltage^characteristic=weak inversion current
complementary mos logic^cmos logic^electronic circuit family^complementary n and p channel devices|paired nmos and pmos;low ideal static conduction path in stable state|complementary pull-up and pull-down networks^component=n-channel and p-channel mosfets
semiconductor freeze out^^semiconductor temperature regime^low temperature dopant ionization incomplete|impurities mostly neutral at low temperature;free carrier density declines strongly|carrier population falls as dopants neutralize^cause=incomplete dopant ionization
""")
infer=G.infer
