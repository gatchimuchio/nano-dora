# SPDX-License-Identifier: Apache-2.0
"""Natural satellite identities and parent body relationships."""
from mmlu_r30s_common import make_graph
G=make_graph("planetary_satellite_identities_r32","""
Moon^^natural satellite^orbits Earth;only natural satellite of Earth^location=Earth;characteristic=only natural satellite of Earth
Phobos^^natural satellite^orbits Mars;larger and inner Martian moon^location=Mars;characteristic=larger and inner Martian moon
Deimos^^natural satellite^orbits Mars;smaller and outer Martian moon^location=Mars;characteristic=smaller and outer Martian moon
Io^^natural satellite^orbits Jupiter;Galilean moon with intense volcanism^location=Jupiter;characteristic=Galilean moon with intense volcanism
Europa^^natural satellite^orbits Jupiter;Galilean moon with icy fractured surface and subsurface ocean^location=Jupiter;characteristic=Galilean moon with icy fractured surface and subsurface ocean
Ganymede^^natural satellite^orbits Jupiter;largest Solar System satellite^location=Jupiter;characteristic=largest Solar System satellite
Callisto^^natural satellite^orbits Jupiter;outermost Galilean moon with heavily cratered surface^location=Jupiter;characteristic=outermost Galilean moon with heavily cratered surface
Amalthea^^natural satellite^orbits Jupiter;largest Jovian inner moon excluding Galileans^location=Jupiter;characteristic=largest Jovian inner moon excluding Galileans
Thebe^^natural satellite^orbits Jupiter;outermost of four classical inner Jovian satellites^location=Jupiter;characteristic=outermost of four classical inner Jovian satellites
Adrastea^^natural satellite^orbits Jupiter;tiny inner moon near edge of main ring^location=Jupiter;characteristic=tiny inner moon near edge of main ring
Metis^^natural satellite^orbits Jupiter;innermost of four classical inner Jovian satellites^location=Jupiter;characteristic=innermost of four classical inner Jovian satellites
Himalia^^natural satellite^orbits Jupiter;largest member of prograde irregular Himalia group^location=Jupiter;characteristic=largest member of prograde irregular Himalia group
Elara^^natural satellite^orbits Jupiter;irregular moon second largest in Himalia group^location=Jupiter;characteristic=irregular moon second largest in Himalia group
Pasiphae^^natural satellite^orbits Jupiter;irregular retrograde satellite namesake of group^location=Jupiter;characteristic=irregular retrograde satellite namesake of group
Sinope^^natural satellite^orbits Jupiter;distant retrograde irregular moon discovered 1914^location=Jupiter;characteristic=distant retrograde irregular moon discovered 1914
Titan moon^^natural satellite^orbits Saturn;largest Saturnian moon with dense nitrogen atmosphere^location=Saturn;characteristic=largest Saturnian moon with dense nitrogen atmosphere
Enceladus^^natural satellite^orbits Saturn;icy moon with active south polar plumes^location=Saturn;characteristic=icy moon with active south polar plumes
Mimas^^natural satellite^orbits Saturn;icy moon with giant Herschel crater^location=Saturn;characteristic=icy moon with giant Herschel crater
Tethys^^natural satellite^orbits Saturn;icy moon with large Odysseus crater^location=Saturn;characteristic=icy moon with large Odysseus crater
Dione^^natural satellite^orbits Saturn;icy moon with wispy fractured terrain^location=Saturn;characteristic=icy moon with wispy fractured terrain
Rhea^^natural satellite^orbits Saturn;second largest Saturnian moon^location=Saturn;characteristic=second largest Saturnian moon
Iapetus^^natural satellite^orbits Saturn;moon with striking brightness dichotomy^location=Saturn;characteristic=moon with striking brightness dichotomy
Hyperion^^natural satellite^orbits Saturn;irregular moon with chaotic rotation^location=Saturn;characteristic=irregular moon with chaotic rotation
Phoebe^^natural satellite^orbits Saturn;large retrograde outer moon^location=Saturn;characteristic=large retrograde outer moon
Janus^^natural satellite^orbits Saturn;coorbital moon with Epimetheus^location=Saturn;characteristic=coorbital moon with Epimetheus
Epimetheus^^natural satellite^orbits Saturn;coorbital moon with Janus^location=Saturn;characteristic=coorbital moon with Janus
Pan moon^^natural satellite^orbits Saturn;small moon within Encke gap^location=Saturn;characteristic=small moon within Encke gap
Daphnis^^natural satellite^orbits Saturn;small moon within Keeler gap^location=Saturn;characteristic=small moon within Keeler gap
Atlas^^natural satellite^orbits Saturn;small moon near outer A ring edge^location=Saturn;characteristic=small moon near outer A ring edge
Prometheus^^natural satellite^orbits Saturn;inner shepherd of F ring^location=Saturn;characteristic=inner shepherd of F ring
Pandora moon^^natural satellite^orbits Saturn;small moon just outside F ring^location=Saturn;characteristic=small moon just outside F ring
Ariel^^natural satellite^orbits Uranus;bright major moon with canyons^location=Uranus;characteristic=bright major moon with canyons
Umbriel^^natural satellite^orbits Uranus;dark major moon with Wunda bright ring^location=Uranus;characteristic=dark major moon with Wunda bright ring
Titania^^natural satellite^orbits Uranus;largest Uranian moon^location=Uranus;characteristic=largest Uranian moon
Oberon^^natural satellite^orbits Uranus;outermost major classical Uranian moon^location=Uranus;characteristic=outermost major classical Uranian moon
Miranda^^natural satellite^orbits Uranus;smallest major classical Uranian moon with coronae^location=Uranus;characteristic=smallest major classical Uranian moon with coronae
Puck^^natural satellite^orbits Uranus;largest inner Uranian moon^location=Uranus;characteristic=largest inner Uranian moon
Cordelia^^natural satellite^orbits Uranus;inner shepherd of epsilon ring^location=Uranus;characteristic=inner shepherd of epsilon ring
Ophelia^^natural satellite^orbits Uranus;outer shepherd of epsilon ring^location=Uranus;characteristic=outer shepherd of epsilon ring
Triton^^natural satellite^orbits Neptune;largest Neptunian moon with retrograde orbit^location=Neptune;characteristic=largest Neptunian moon with retrograde orbit
Nereid^^natural satellite^orbits Neptune;moon with highly eccentric orbit^location=Neptune;characteristic=moon with highly eccentric orbit
Proteus^^natural satellite^orbits Neptune;large irregularly shaped inner Neptunian moon^location=Neptune;characteristic=large irregularly shaped inner Neptunian moon
Larissa^^natural satellite^orbits Neptune;inner irregular moon confirmed by Voyager^location=Neptune;characteristic=inner irregular moon confirmed by Voyager
Galatea^^natural satellite^orbits Neptune;inner moon associated with Adams ring arcs^location=Neptune;characteristic=inner moon associated with Adams ring arcs
Despina^^natural satellite^orbits Neptune;inner moon near Le Verrier ring^location=Neptune;characteristic=inner moon near Le Verrier ring
Naiad^^natural satellite^orbits Neptune;closest known Neptunian moon to planet^location=Neptune;characteristic=closest known Neptunian moon to planet
Thalassa^^natural satellite^orbits Neptune;next outer Neptunian moon after Naiad^location=Neptune;characteristic=next outer Neptunian moon after Naiad
Charon^^natural satellite^orbits Pluto;largest Plutonian moon and major binary companion^location=Pluto;characteristic=largest Plutonian moon and major binary companion
Nix^^natural satellite^orbits Pluto;small irregular Plutonian satellite discovered 2005^location=Pluto;characteristic=small irregular Plutonian satellite discovered 2005
Hydra moon^^natural satellite^orbits Pluto;outermost known Plutonian moon^location=Pluto;characteristic=outermost known Plutonian moon
Kerberos^^natural satellite^orbits Pluto;small moon orbiting between Nix and Hydra^location=Pluto;characteristic=small moon orbiting between Nix and Hydra
Styx^^natural satellite^orbits Pluto;small moon orbiting interior to Nix^location=Pluto;characteristic=small moon orbiting interior to Nix
""")
infer=G.infer
