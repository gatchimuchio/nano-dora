# SPDX-License-Identifier: Apache-2.0
"""Manufacturing processes, component mechanics, and structural concepts."""
from mmlu_r30s_common import make_graph
G=make_graph("manufacturing_structural_r30","""
casting^^manufacturing process^molten material poured into mold|liquid material fills mold;solidifies into required shape|solidification in mold^function=form near-net shape
forging^^manufacturing process^deforms solid metal by compression|compressive shaping forces;hammer or press forms workpiece|metal shaped without melting^function=shape metal by compression
rolling^^manufacturing process^material passes between rollers|rotating rolls;reduces thickness or changes cross section|compressive deformation in rolls^function=reduce thickness
extrusion^^manufacturing process^material forced through shaped die|pushes material through die;constant cross-sectional profile|continuous profile product^function=form constant cross section
wire drawing^^manufacturing process^wire pulled through die|pulling rod through opening;reduces cross-sectional area|elongates and thins wire^function=reduce wire diameter
sheet metal deep drawing^^manufacturing process^sheet drawn into die cavity|sheet blank pulled inward;cups or hollow shapes formed|punch and die shape sheet^product=hollow sheet metal component
milling^^machining process^rotating multi-edge cutter|rotating cutting tool;material removed from workpiece surface|intermittent cutting teeth^function=remove material with rotary cutter
turning^^machining process^rotating workpiece|workpiece rotates on lathe;stationary or traversing single-point tool|single-point cutting^function=produce rotationally symmetric surfaces
drilling^^machining process^rotating drill bit|drill cutting tool;produces circular hole|axial feed into workpiece^function=produce holes
reaming^^machining process^enlarges existing hole slightly|finishes existing drilled hole;improves dimensional accuracy and surface finish|accurate hole diameter^function=finish hole diameter
grinding^^machining process^abrasive particles remove material|abrasive wheel;fine dimensional finish|surface finishing by abrasion^function=remove material by abrasion
honing^^machining process^abrasive stones contact bore|abrasive honing stones;combined reciprocating and rotating motion|internal bore finish^function=improve bore finish
lapping^^machining process^loose fine abrasive between surfaces|abrasive slurry at contact;produces highly accurate surface|fine flat surface finish^function=precision surface finishing
additive manufacturing^three-dimensional printing^manufacturing process^builds part layer by layer|successive material layers;derived from digital model|digital three-dimensional model^function=construct parts by material addition
powder metallurgy^^manufacturing process^metal powder compacted|compaction of metal particles;sintering bonds particles|heated below bulk melting temperature^function=produce consolidated powder components
sintering^^manufacturing process^particles bond by thermal treatment|thermal consolidation of powder;below major constituent melting point|without bulk melting^function=bond powder particles
injection molding^^manufacturing process^molten polymer injected under pressure|pressurized molten plastic;closed mold cavity|solidifies in cooled mold^function=form polymer molded parts
blow molding^^manufacturing process^inflates softened plastic parison|expands heated polymer by gas pressure;against mold inner wall|forms hollow plastic container^function=produce hollow polymer articles
thermoforming^^manufacturing process^heated thermoplastic sheet|softened plastic sheet;draped or drawn over mold|shaped using mold and pressure difference^function=shape heated plastic sheet
investment casting^^casting process^expendable wax pattern|lost wax pattern;ceramic shell mold|refractory mold formed around pattern^characteristic=expendable pattern
sand casting^^casting process^sand mold|packed sand cavity;molten material fills cavity|casting solidifies in mold^component=sand mold
die casting^^casting process^molten metal pressure injected|pressure-assisted molten metal fill;reusable metal die|permanent metallic mold^component=metal die
welding^^joining process^permanent joining of materials|coalescence of materials;localized heat or pressure|fusion or solid-state bonding^function=create permanent joint
brazing^^joining process^filler metal melts above 450 degrees celsius|high-temperature molten filler;base materials remain solid|does not melt base metal^characteristic=molten filler above soldering range
soldering^^joining process^low-temperature filler alloy melts|filler below brazing temperature;base materials remain unmelted|base metals stay solid^function=join with low-melting filler metal
adhesive bonding^^joining process^adhesive or polymer layer|bonding agent between adherends;interfacial adhesion transfers load|bonded joint through adhesive^component=adhesive
interference fit^^mechanical joint^shaft nominally larger than hole|negative clearance;assembly creates contact pressure|compressive fit pressure^characteristic=negative clearance
clearance fit^^mechanical joint^hole larger than mating shaft|positive clearance;freely assembled mating parts|space between components^characteristic=positive clearance
transition fit^^mechanical joint^tolerance bands overlap|overlapping size tolerances;either slight clearance or interference|fit can be clearance or interference^characteristic=possible clearance or interference
rolling element bearing^^mechanical component^balls or rollers between races|rolling elements and raceways;reduces sliding friction during rotation|supports rotating shaft^component=rolling elements
journal bearing^^mechanical component^shaft journal rotates in sleeve|sliding support around shaft;lubricating film supports load|fluid film or sliding interface^function=support radial rotating load
thrust bearing^^mechanical component^axial load support|resists force along shaft;permits rotation under axial load|shaft axis load direction^function=support axial load
spur gear^^gear type^straight teeth parallel to axis|gear teeth parallel to shaft;meshes parallel shafts|parallel axes^characteristic=straight teeth
helical gear^^gear type^teeth inclined to gear axis|helical tooth traces;gradual tooth engagement|overlapping teeth engagement^characteristic=angled teeth
bevel gear^^gear type^conical pitch surfaces|gear teeth on cone;intersecting shaft axes|changes shaft direction^function=transmit motion between intersecting shafts
worm gear^^gear type^screw-shaped worm|helical screw-like driver;meshes worm wheel|typically nonintersecting axes^component=worm and worm wheel
cantilever beam^^structural component^fixed at one end|built-in support at one end;other end free|unsupported distal end^characteristic=fixed and free ends
simply supported beam^^structural component^pin and roller supports|simple supports at two locations;rotations not restrained at supports|ends free to rotate^characteristic=rotation-permitting supports
truss^^structural system^triangulated framework|assembly of straight members;members primarily carry axial load|ideal pin-jointed members^characteristic=primarily axial member forces
buckling^^structural failure mode^compressive loading|axial compression;lateral instability|sudden deflection from straight state^cause=compressive instability
""")
infer=G.infer
