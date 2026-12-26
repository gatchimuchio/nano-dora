# SPDX-License-Identifier: Apache-2.0
"""Independent domain concept and entity relations; benchmark-blind declarations."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r30h_employment",concept_rows("""
job analysis~~human resources method~systematic study of job tasks|identifies duties and responsibilities;knowledge skills and abilities required|information about job requirements~function=establish job content and requirements
job description~~human resources document~duties and responsibilities|job tasks listed;describes what jobholder does|working conditions and reporting relationships~function=describe job duties
job specification~~human resources document~required qualifications|skills and abilities needed;person requirements for job|education and experience criteria~function=describe required candidate qualifications
job evaluation~~human resources method~assess relative value of jobs|compare jobs within organization;determine compensation relationships|job content not individual performance~function=establish internal pay relationships
structured interview~~selection method~same predetermined questions|standardized questions;consistent scoring criteria|all candidates evaluated consistently~function=standardize interview evidence
behavioral interview~~selection method~asks about past behavior|past specific experiences;predict future job behavior|examples of actual conduct~function=assess prior behavioral evidence
situational interview~~selection method~hypothetical work scenario|asks what applicant would do;proposed response to job situation|judgment in future event~function=assess proposed job behavior
assessment center~~selection method~multiple job simulations|role plays and exercises;trained assessors observe behavior|evaluate managerial competencies~function=evaluate competencies using simulations
realistic job preview~~recruitment method~provides favorable and unfavorable job information|honest portrayal of job;before acceptance|aligns applicant expectations~function=align employee expectations with job realities
onboarding~~human resources process~new employee integration|new hire orientation;learn role culture and procedures|socialization into workplace~function=integrate new employees
mentoring~~development method~experienced person guides less experienced colleague|developmental relationship;career and personal guidance|long-term support~function=support professional development
coaching~~development method~targeted individualized feedback|guidance on specific skills;improve current performance|performance goals~function=improve specific performance behaviors
succession planning~~human resources process~identify future leadership candidates|prepare internal replacements;critical positions may become vacant|development pipeline~function=prepare for key position transitions
competency model~~human resources tool~defines expected capabilities|knowledge skills and behaviors;linked to successful role performance|consistent assessment framework~function=specify job performance capabilities
360-degree feedback~~performance appraisal method~feedback from multiple sources|peers subordinates supervisors;self and others evaluate performance|multi-rater perspective~function=combine perspectives on performance
behaviorally anchored rating scale~bars~performance appraisal method~rating levels anchored to behavior examples|observable behaviors define scale points;ratings tied to concrete performance|behavior-specific standards~function=anchor ratings in behavioral evidence
forced distribution appraisal~~performance appraisal method~employees placed into fixed rating proportions|predetermined performance categories;limits count per category|relative ranking distribution~function=allocate ratings across required proportions
recency bias in appraisal~~appraisal error~recent performance events|latest incidents dominate;earlier evaluation period underweighted|rating distorted toward recent behavior~function=identify overweighted recent events
leniency error~~appraisal error~consistently assigns high ratings|overly favorable scores;performance distinctions distorted|rating inflation~function=identify overly favorable evaluator ratings
central tendency error~~appraisal error~rates everyone near midpoint|avoids high and low ratings;compresses evaluations|moderate scores regardless of variation~function=identify midpoint-biased ratings
internal pay equity~~compensation principle~fairness among jobs within organization|compare internal compensation;relative value and responsibility|equitable pay relationship~function=align internal compensation with job value
external pay competitiveness~~compensation principle~pay compared with external labor market|market wage comparisons;attract retain employees|compensation relative to competitors~function=align wages with labor market
piece rate pay~~compensation scheme~pay per unit produced|compensation tied to count of output;each unit earns set amount|individual production basis~function=link pay to unit output
gainsharing~~compensation scheme~group shares productivity improvements|bonus tied to measured operational savings;collective performance gains|shared formula~function=reward group efficiency improvement
profit sharing~~compensation scheme~employees receive portion of profits|bonus depends on organizational profit;collective financial result|distribution of realized profit~function=share financial success
collective bargaining~~labor relations process~employees represented collectively|union and employer negotiate;employment conditions agreement|wages and working terms~function=negotiate employment terms collectively
grievance procedure~~labor relations process~formal employee complaint process|specified steps for disputes;interpret or enforce agreement|resolve workplace concern~function=resolve disputes through defined process
psychological contract~~employment concept~unwritten mutual expectations|implicit perceived commitments;employee and employer obligations|not necessarily formal contractual terms~function=describe perceived relational obligations
organizational citizenship behavior~~employment concept~discretionary extra-role behavior|voluntary helpful actions;contributes to organization beyond formal duties|not formally required~function=support organizational functioning through extra-role action
job embeddedness~~employment concept~links fit and sacrifice|work and community attachments;cost of leaving organization|retention forces~function=explain employee retention attachments
"""),entity_rows("""

"""))
infer=G.infer
