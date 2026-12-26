# SPDX-License-Identifier: Apache-2.0
"""Geometric/physical optics and classical electric and magnetic fields."""
from mmlu_r30s_common import make_graph
G=make_graph("optics_electromagnetism_r30","""
focal point^^optical structure^parallel rays converge|parallel rays appear to diverge;point associated with lens or mirror|optical focusing point^characteristic=point for parallel rays
converging lens^convex lens^optical component^positive focal length|focuses parallel rays;thicker at center than edge|convex in common medium^function=converge light
diverging lens^concave lens^optical component^negative focal length|diverges parallel rays;thinner at center than edge|concave in common medium^function=diverge light
real image^^optical image^light rays physically converge|actual intersection of rays;can be projected onto screen|forms on screen^characteristic=actual ray convergence
virtual image^^optical image^rays appear to originate from point|apparent ray intersection;cannot be projected directly onto screen|no actual convergence at image^characteristic=apparent ray origin
spherical aberration^^optical aberration^marginal and paraxial rays|rays far from and near axis;different focal positions|focus at different axial positions^cause=ray height dependence of focus
chromatic aberration^^optical aberration^different wavelengths focus differently|different color focal lengths;dispersion of refractive index|wavelength-dependent refraction^cause=material dispersion
astigmatism optical aberration^^optical aberration^different focal positions in orthogonal meridians|tangential and sagittal focus;point forms two line foci|different curvatures across meridians^characteristic=meridional focus difference
refractive index^^optical property^ratio of vacuum light speed to medium phase speed|c divided by phase velocity;dimensionless optical property|changes refraction angle^characteristic=ratio of speeds
snell law^^optical law^refractive indices multiplied by sines of angles|n one sine theta one equals n two sine theta two;relates incidence and refraction angles|angles to interface normal^function=relate incident and refracted direction
critical angle^^optical property^incident angle at boundary from high to low index|higher-to-lower refractive index interface;refracted angle equals ninety degrees|grazing refracted ray^characteristic=threshold of total internal reflection
brewster angle^^optical property^reflected p polarization vanishes|zero reflected parallel polarization;reflected and refracted rays perpendicular|right angle between reflection and transmission^characteristic=zero p-polarized reflection
diffraction grating^^optical component^periodically spaced grooves|array of regularly spaced slits;wavelength-dependent interference maxima|angularly separated spectral orders^function=separate wavelengths
interferometer^^optical instrument^splits and recombines light beams|two or more coherent paths;interference phase measurement|observes fringe changes^function=measure optical path differences
michelson interferometer^^optical instrument^beam splitter creates two arms|two perpendicular optical arms;mirrors return beams to splitter|recombined reflected beams^component=beam splitter
coherence^^wave property^stable phase relationship|predictable phase difference;correlation in space or time|phase correlation^characteristic=stable phase relation
monochromatic light^^optical radiation^single wavelength|narrow wavelength range;single optical frequency|narrow spectral bandwidth^characteristic=single frequency
spatial coherence^^wave property^phase correlation between points in space|correlation across wavefront;interference across separated apertures|phase relation at distinct locations^characteristic=spatial phase correlation
temporal coherence^^wave property^phase correlation over time|field correlation at different times;related to spectral bandwidth|coherence time^characteristic=time phase correlation
rayleigh criterion^^optical resolution criterion^diffraction maximum of one image|central bright maximum;coincides with first minimum of another|first diffraction minimum^function=estimate distinguishability of point images
electric field^^electromagnetic field^electric force per unit positive test charge|force divided by test charge;defined at spatial point|field around charges^unit=newton per coulomb
electric potential^^electromagnetic quantity^electric potential energy per unit charge|energy per test charge;scalar potential difference|voltage difference^unit=volt
electric dipole^^electromagnetic system^two equal opposite charges|positive and negative equal charges;separated by distance|spatial separation of charges^component=opposite charges
electric flux^^electromagnetic quantity^surface integral of electric field|electric field through surface;normal component integrated over area|field dot area^unit=newton meter squared per coulomb
gauss law^^electromagnetic law^electric flux through closed surface|closed surface electric flux;proportional to enclosed charge|enclosed charge divided by permittivity^function=relate closed electric flux to charge
equipotential surface^^electromagnetic geometry^constant electric potential everywhere|all points same potential;no work moving charge along surface|electric field normal to surface^characteristic=constant electric potential
capacitance^^electromagnetic property^stored charge divided by potential difference|charge per unit voltage;geometry and dielectric determine value|depends on conductor configuration^unit=farad
dielectric polarization^^electric material response^bound charge displacement|alignment of electric dipoles;applied electric field|external electric field^effect=bound charge separation
electric susceptibility^^electric material property^polarization response to electric field|ratio of polarization to applied field;dimensionless in common si convention|linear dielectric response^characteristic=dimensionless polarization response
permittivity^^electric material property^electric displacement response|relates electric displacement to electric field;characterizes dielectric medium|electrical material response^unit=farad per meter
magnetic permeability^^magnetic material property^magnetic flux density response|relates magnetic flux density to magnetic field intensity;magnetic material constitutive property|magnetic response^unit=henry per meter
lorentz force^^electromagnetic force^force on charged particle|charged particle in fields;electric field plus velocity cross magnetic field|velocity-dependent magnetic component^function=describe electromagnetic force
magnetic flux^^electromagnetic quantity^magnetic field surface integral|magnetic field through surface;normal component integrated over area|magnetic field dot area^unit=weber
faraday law^^electromagnetic law^time rate of change of magnetic flux|changing magnetic flux;induced electromotive force|minus flux time derivative^function=relate changing flux to induced emf
lenz law^^electromagnetic law^induced current produces magnetic field|induced magnetic response;opposes change in magnetic flux|opposes flux change^function=determine induction direction
ampere maxwell law^^electromagnetic law^circulation of magnetic field|magnetic field line integral;current and displacement current|conduction current and changing electric flux^function=relate magnetic circulation to currents
displacement current^^electromagnetic quantity^time-varying electric displacement|changing electric flux;contributes to magnetic field|acts as source of magnetic circulation^cause=changing electric field
poynting vector^^electromagnetic quantity^cross product of electric field and magnetic field intensity|e cross h;electromagnetic energy flow per area|power flux density^unit=watt per square meter
electromagnetic plane wave^^electromagnetic radiation^mutually perpendicular electric and magnetic fields|orthogonal electric and magnetic fields;perpendicular propagation direction|fields transverse to travel^characteristic=transverse electric and magnetic fields
skin effect^^current distribution phenomenon^alternating current concentrated near conductor surface|current density highest near surface;stronger at higher frequency|decreasing penetration with frequency^effect=nonuniform alternating current density
eddy current^^induction phenomenon^closed loops of induced current|circulating current loops;conductive body under changing magnetic flux|changing magnetic field through conductor^cause=electromagnetic induction
""")
infer=G.infer
