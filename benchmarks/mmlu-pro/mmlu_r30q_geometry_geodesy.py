# SPDX-License-Identifier: Apache-2.0
"""Map scale, slope, geographic coordinate and linear transect measures."""
from mmlu_r30q_support import *

def maps(n,l,quantity):
    positive(n,l)
    # map distance cm, ground distance km
    return n*l/F(100000) if quantity=="distance" else (n/F(100000))**2*l

def angle(h,r,kind):
    positive(r)
    return h/r if kind=="grade" else math.degrees(math.atan(float(h/r)))

def sphere(r,d):
    positive(r)
    if not 0<=d<=180:raise ValueError("minor arc central angle")
    return float(r)*math.radians(float(d))

def horiz(dist,h):
    positive(dist)
    if abs(h)>dist:raise ValueError("incompatible geometric triangle")
    return math.sqrt(float(dist*dist-h*h))

MODELS=(
 Model(r"map with an exact representative fraction 1:n",{"n":scalar("n|scale denominator"),"l":unit("map distance|measured map length","cm","centimeters")},{
 r"ground distance in kilometers":out("map_ground_distance","multiply map length by scale then convert centimeters to kilometers",lambda **v:maps(**v,quantity="distance"),units=("km","kilometers"))}),
 Model(r"map area with an exact representative fraction 1:n",{"n":scalar("n|scale denominator"),"l":unit("measured map area|map area","cm^2")},{
 r"ground area in square kilometers":out("map_ground_area","square linear scale factor for area conversion",lambda **v:maps(**v,quantity="area"))}),
 Model(r"survey grade on a planar slope|road grade on a straight planar slope|road on a planar slope",{"h":unit("vertical change|vertical rise|rise","m","meters"),"r":unit("horizontal run|run","m","meters")},{
 r"grade as a %age|% grade":out("survey_grade","vertical rise divided by horizontal run, not slope distance",lambda **v:angle(**v,kind="grade"),kind="rate"),
 r"slope angle(?: in degrees)?":out("survey_angle","arctangent of signed rise/run in degrees",lambda **v:angle(**v,kind="angle"),units=("degrees",),approx=True)}),
 Model(r"spherical great-circle minor arc",{"r":unit("sphere radius|radius","km","kilometers"),"d":unit("central angle","degrees","degree")},{
 r"arc length(?: in kilometers)?":out("great_circle_arc","sphere radius times central angle in radians",sphere,units=("km","kilometers"),approx=True)}),
 Model(r"straight survey line with elevation difference",{"dist":unit("slope distance|slant distance","m","meters"),"h":unit("elevation difference|vertical difference","m","meters")},{
 r"horizontal distance(?: in meters)?":out("survey_horizontal_distance","right triangle horizontal projection sqrt(slant^2-vertical^2)",horiz,units=("m","meters"),approx=True)})
)
def infer(question,choices):return infer_models(question,choices,MODELS)
