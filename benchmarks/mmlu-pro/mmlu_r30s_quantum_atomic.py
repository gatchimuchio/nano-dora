# SPDX-License-Identifier: Apache-2.0
"""Quantum, atomic, and radioactive observation principles; no device tactics."""
from mmlu_r30s_common import make_graph
G=make_graph("quantum_atomic_r30","""
wave particle duality^^quantum principle^wave interference behavior|wave-like diffraction;particle-like detection events|localized quanta^characteristic=wave and particle behavior
de broglie wavelength^^quantum quantity^associated wavelength of matter particle|matter wave wavelength;planck constant divided by momentum|inverse relation to momentum^unit=meter
born probability rule^^quantum principle^squared magnitude of wavefunction|modulus squared of amplitude;probability density|probability of measurement outcome^function=assign quantum measurement probabilities
quantum superposition^^quantum principle^linear combination of quantum states|sum of state amplitudes;coherent relative phases|interference of amplitudes^characteristic=linear combination of states
quantum entanglement^^quantum state property^composite state not factorable|nonseparable joint state;measurement correlations|nonclassical correlations^characteristic=nonseparability
quantum tunneling^^quantum phenomenon^barrier penetration|transmission through potential barrier;energy below classical barrier height|classically forbidden region^characteristic=nonzero classically forbidden transmission
heisenberg uncertainty principle^^quantum principle^noncommuting observables|position and momentum;lower bound on uncertainty product|minimal product of standard deviations^characteristic=intrinsic uncertainty tradeoff
pauli exclusion principle^^quantum principle^identical fermions|indistinguishable fermionic particles;cannot occupy same single-particle state|no identical complete quantum state^characteristic=fermionic exclusion
fermion^^quantum particle class^half-integer intrinsic spin|half integral spin;antisymmetric exchange state|obeys fermi-dirac statistics^characteristic=half-integer spin
boson^^quantum particle class^integer intrinsic spin|integral spin;symmetric exchange state|obeys bose-einstein statistics^characteristic=integer spin
quantum harmonic oscillator^^quantum model^quadratic potential|parabolic confining potential;equally spaced energy levels|discrete energy ladder^characteristic=equally spaced energies
zero-point energy^^quantum quantity^ground state energy remains nonzero|nonzero lowest oscillator energy;even at absolute zero|quantum ground state motion^characteristic=ground-state energy
principal quantum number^^atomic quantum number^labels electron shell|shell index;positive integer|n equals one two and so on^characteristic=positive integer
orbital angular momentum quantum number^azimuthal quantum number^atomic quantum number^labels subshell angular momentum|orbital shape quantum number;ranges from zero to n minus one|integers below principal quantum number^characteristic=subshell index
magnetic quantum number^^atomic quantum number^projection of orbital angular momentum|orbital orientation quantum number;integer from minus l to plus l|magnetic projection range^characteristic=angular momentum projection
spin magnetic quantum number^^atomic quantum number^electron spin projection|spin orientation;plus or minus one half|two allowed projection values^characteristic=two spin projections
atomic orbital^^atomic structure model^one-electron wavefunction|spatial electron wavefunction;probability distribution around nucleus|electron probability density^characteristic=electron spatial state
aufbau principle^^electron configuration rule^lower-energy orbitals filled first|fills orbitals in energy order;ground-state electron configuration|constructs lowest energy configuration^function=construct ground-state configurations
hund rule^^electron configuration rule^degenerate orbitals occupied singly first|singly fill equal-energy orbitals;parallel spins before pairing|maximizes unpaired parallel spins^function=distribute electrons among degenerate orbitals
electron shielding^^atomic phenomenon^inner electrons screen nuclear charge|core electrons reduce nuclear attraction;outer electron sees reduced attraction|effective nuclear charge decreases^effect=reduced nuclear attraction
effective nuclear charge^^atomic property^net attraction from nucleus|effective charge felt by electron;accounts for electron shielding|screening corrections^characteristic=screened nuclear charge
atomic emission spectrum^^spectral observation^bright discrete spectral lines|emitted spectral lines;transitions to lower energy states|radiative deexcitation^cause=downward energy transitions
atomic absorption spectrum^^spectral observation^dark lines in continuum|missing wavelengths in transmitted light;transitions to higher energy states|photons absorbed by atoms^cause=upward energy transitions
selection rule^^quantum transition rule^allowed changes in quantum numbers|constraint on quantum transitions;transition matrix element may vanish|symmetry restricts transitions^function=identify allowed transitions
zeeman effect^^atomic spectral phenomenon^spectral line splitting|splits energy levels;applied magnetic field|external magnetic field^cause=magnetic field
stark effect^^atomic spectral phenomenon^spectral line shift or splitting|energy levels shifted;applied electric field|external electric field^cause=electric field
fine structure^^atomic spectral phenomenon^small splitting of atomic levels|small energy level separations;spin-orbit interaction|relativistic corrections^cause=spin-orbit and relativistic corrections
hyperfine structure^^atomic spectral phenomenon^nuclear spin interacts with electron state|nuclear magnetic moment interaction;small splitting of energy levels|hyperfine level separations^cause=nuclear-electronic interaction
isotope^^nuclear species relationship^same number of protons|same atomic number;different neutron number|different mass number^characteristic=same atomic number
isobar nuclides^^nuclear species relationship^same mass number|same total nucleon number;different proton numbers|different atomic number^characteristic=same mass number
isotone^^nuclear species relationship^same number of neutrons|same neutron count;different atomic number|different proton number^characteristic=same neutron number
mass defect^^nuclear property^sum of separate nucleon masses|mass of separated constituents;exceeds bound nuclear mass|bound system has lower mass^characteristic=mass difference due to binding
nuclear binding energy^^nuclear property^energy required to separate nucleus|energy to disassemble into nucleons;mass defect times speed of light squared|rest mass difference^unit=electronvolt
alpha decay^^radioactive transformation^emission of helium nucleus|alpha particle emission;mass number decreases by four|atomic number decreases by two^product=helium nucleus
beta minus decay^^radioactive transformation^neutron transforms into proton|neutron to proton;electron and electron antineutrino emitted|beta minus emission^product=electron and electron antineutrino
beta plus decay^^radioactive transformation^proton transforms into neutron|proton to neutron;positron and electron neutrino emitted|beta plus emission^product=positron and electron neutrino
electron capture^^radioactive transformation^proton captures orbital electron|capture of inner atomic electron;neutron and electron neutrino produced|proton converts to neutron^product=neutron and electron neutrino
gamma transition^^radioactive transformation^excited nucleus loses energy|nuclear deexcitation;emission of photon without nucleon change|atomic and mass numbers unchanged^product=high-energy photon
radioactive activity^^nuclear measurement^number of decays per unit time|disintegration rate;proportional to number of unstable nuclei|decay constant times population^unit=becquerel
absorbed radiation dose^^radiation measurement^energy deposited in material|deposited ionizing energy;per unit mass|energy divided by mass^unit=gray
equivalent radiation dose^^radiation measurement^absorbed dose weighted by radiation type|radiation weighting factor;radiological protection quantity|biological weighting^unit=sievert
decay constant^^radioactive transformation quantity^probability per unit time for nucleus to decay|decay probability rate;inverse relation to half-life|ln two divided by half-life^unit=per second
""")
infer=G.infer
