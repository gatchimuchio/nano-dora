# SPDX-License-Identifier: Apache-2.0
"""Messier catalogue object identities, physical categories, and locations."""
from mmlu_r30s_common import make_graph
G=make_graph("messier_catalogue_1_r33","""
Messier 1^M1^supernova remnant^Messier catalogue number 1;object class supernova remnant in Taurus^characteristic=Messier catalogue number 1;characteristic=object class supernova remnant;location=Taurus constellation
Messier 2^M2^globular cluster^Messier catalogue number 2;object class globular cluster in Aquarius^characteristic=Messier catalogue number 2;characteristic=object class globular cluster;location=Aquarius constellation
Messier 3^M3^globular cluster^Messier catalogue number 3;object class globular cluster in Canes Venatici^characteristic=Messier catalogue number 3;characteristic=object class globular cluster;location=Canes Venatici constellation
Messier 4^M4^globular cluster^Messier catalogue number 4;object class globular cluster in Scorpius^characteristic=Messier catalogue number 4;characteristic=object class globular cluster;location=Scorpius constellation
Messier 5^M5^globular cluster^Messier catalogue number 5;object class globular cluster in Serpens^characteristic=Messier catalogue number 5;characteristic=object class globular cluster;location=Serpens constellation
Messier 6^M6^open cluster^Messier catalogue number 6;object class open cluster in Scorpius^characteristic=Messier catalogue number 6;characteristic=object class open cluster;location=Scorpius constellation
Messier 7^M7^open cluster^Messier catalogue number 7;object class open cluster in Scorpius^characteristic=Messier catalogue number 7;characteristic=object class open cluster;location=Scorpius constellation
Messier 8^M8^emission nebula^Messier catalogue number 8;object class emission nebula in Sagittarius^characteristic=Messier catalogue number 8;characteristic=object class emission nebula;location=Sagittarius constellation
Messier 9^M9^globular cluster^Messier catalogue number 9;object class globular cluster in Ophiuchus^characteristic=Messier catalogue number 9;characteristic=object class globular cluster;location=Ophiuchus constellation
Messier 10^M10^globular cluster^Messier catalogue number 10;object class globular cluster in Ophiuchus^characteristic=Messier catalogue number 10;characteristic=object class globular cluster;location=Ophiuchus constellation
Messier 11^M11^open cluster^Messier catalogue number 11;object class open cluster in Scutum^characteristic=Messier catalogue number 11;characteristic=object class open cluster;location=Scutum constellation
Messier 12^M12^globular cluster^Messier catalogue number 12;object class globular cluster in Ophiuchus^characteristic=Messier catalogue number 12;characteristic=object class globular cluster;location=Ophiuchus constellation
Messier 13^M13^globular cluster^Messier catalogue number 13;object class globular cluster in Hercules^characteristic=Messier catalogue number 13;characteristic=object class globular cluster;location=Hercules constellation
Messier 14^M14^globular cluster^Messier catalogue number 14;object class globular cluster in Ophiuchus^characteristic=Messier catalogue number 14;characteristic=object class globular cluster;location=Ophiuchus constellation
Messier 15^M15^globular cluster^Messier catalogue number 15;object class globular cluster in Pegasus^characteristic=Messier catalogue number 15;characteristic=object class globular cluster;location=Pegasus constellation
Messier 16^M16^emission nebula and open cluster^Messier catalogue number 16;object class emission nebula and open cluster in Serpens^characteristic=Messier catalogue number 16;characteristic=object class emission nebula and open cluster;location=Serpens constellation
Messier 17^M17^emission nebula^Messier catalogue number 17;object class emission nebula in Sagittarius^characteristic=Messier catalogue number 17;characteristic=object class emission nebula;location=Sagittarius constellation
Messier 18^M18^open cluster^Messier catalogue number 18;object class open cluster in Sagittarius^characteristic=Messier catalogue number 18;characteristic=object class open cluster;location=Sagittarius constellation
Messier 19^M19^globular cluster^Messier catalogue number 19;object class globular cluster in Ophiuchus^characteristic=Messier catalogue number 19;characteristic=object class globular cluster;location=Ophiuchus constellation
Messier 20^M20^emission and reflection nebula^Messier catalogue number 20;object class emission and reflection nebula in Sagittarius^characteristic=Messier catalogue number 20;characteristic=object class emission and reflection nebula;location=Sagittarius constellation
Messier 21^M21^open cluster^Messier catalogue number 21;object class open cluster in Sagittarius^characteristic=Messier catalogue number 21;characteristic=object class open cluster;location=Sagittarius constellation
Messier 22^M22^globular cluster^Messier catalogue number 22;object class globular cluster in Sagittarius^characteristic=Messier catalogue number 22;characteristic=object class globular cluster;location=Sagittarius constellation
Messier 23^M23^open cluster^Messier catalogue number 23;object class open cluster in Sagittarius^characteristic=Messier catalogue number 23;characteristic=object class open cluster;location=Sagittarius constellation
Messier 24^M24^star cloud^Messier catalogue number 24;object class star cloud in Sagittarius^characteristic=Messier catalogue number 24;characteristic=object class star cloud;location=Sagittarius constellation
Messier 25^M25^open cluster^Messier catalogue number 25;object class open cluster in Sagittarius^characteristic=Messier catalogue number 25;characteristic=object class open cluster;location=Sagittarius constellation
Messier 26^M26^open cluster^Messier catalogue number 26;object class open cluster in Scutum^characteristic=Messier catalogue number 26;characteristic=object class open cluster;location=Scutum constellation
Messier 27^M27^planetary nebula^Messier catalogue number 27;object class planetary nebula in Vulpecula^characteristic=Messier catalogue number 27;characteristic=object class planetary nebula;location=Vulpecula constellation
Messier 28^M28^globular cluster^Messier catalogue number 28;object class globular cluster in Sagittarius^characteristic=Messier catalogue number 28;characteristic=object class globular cluster;location=Sagittarius constellation
Messier 29^M29^open cluster^Messier catalogue number 29;object class open cluster in Cygnus^characteristic=Messier catalogue number 29;characteristic=object class open cluster;location=Cygnus constellation
Messier 30^M30^globular cluster^Messier catalogue number 30;object class globular cluster in Capricornus^characteristic=Messier catalogue number 30;characteristic=object class globular cluster;location=Capricornus constellation
Messier 31^M31^spiral galaxy^Messier catalogue number 31;object class spiral galaxy in Andromeda^characteristic=Messier catalogue number 31;characteristic=object class spiral galaxy;location=Andromeda constellation
Messier 32^M32^compact elliptical galaxy^Messier catalogue number 32;object class compact elliptical galaxy in Andromeda^characteristic=Messier catalogue number 32;characteristic=object class compact elliptical galaxy;location=Andromeda constellation
Messier 33^M33^spiral galaxy^Messier catalogue number 33;object class spiral galaxy in Triangulum^characteristic=Messier catalogue number 33;characteristic=object class spiral galaxy;location=Triangulum constellation
Messier 34^M34^open cluster^Messier catalogue number 34;object class open cluster in Perseus^characteristic=Messier catalogue number 34;characteristic=object class open cluster;location=Perseus constellation
Messier 35^M35^open cluster^Messier catalogue number 35;object class open cluster in Gemini^characteristic=Messier catalogue number 35;characteristic=object class open cluster;location=Gemini constellation
Messier 36^M36^open cluster^Messier catalogue number 36;object class open cluster in Auriga^characteristic=Messier catalogue number 36;characteristic=object class open cluster;location=Auriga constellation
Messier 37^M37^open cluster^Messier catalogue number 37;object class open cluster in Auriga^characteristic=Messier catalogue number 37;characteristic=object class open cluster;location=Auriga constellation
""")
infer=G.infer
