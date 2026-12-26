# SPDX-License-Identifier: Apache-2.0
"""Independent typed human/social domain facts: united states economic social statutes."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r37h_united_states_economic_social_statutes",concept_rows("""

"""),entity_rows("""
Morrill Land Grant Act of 1862~~year=1862;location=United States
Homestead Act of 1862~~year=1862;location=United States
Pendleton Civil Service Reform Act~~year=1883;location=United States
Interstate Commerce Act of 1887~~year=1887;location=United States
Sherman Antitrust Act~~year=1890;location=United States
Pure Food and Drug Act~~year=1906;location=United States
Federal Reserve Act~~year=1913;location=United States
Clayton Antitrust Act~~year=1914;location=United States
Federal Trade Commission Act~~year=1914;location=United States
Securities Act of 1933~~year=1933;location=United States
Securities Exchange Act of 1934~~year=1934;location=United States
National Labor Relations Act~~year=1935;location=United States
Social Security Act of 1935~~year=1935;location=United States
Fair Labor Standards Act of 1938~~year=1938;location=United States
Servicemen's Readjustment Act of 1944~~year=1944;location=United States
Employment Act of 1946~~year=1946;location=United States
Taft Hartley Act~~year=1947;location=United States
Landrum Griffin Act~~year=1959;location=United States
Equal Pay Act of 1963~~year=1963;location=United States
National Environmental Policy Act~~year=1970;location=United States
Employee Retirement Income Security Act~~year=1974;location=United States
Racketeer Influenced and Corrupt Organizations Act~~year=1970;location=United States
Americans with Disabilities Act of 1990~~year=1990;location=United States
Sarbanes Oxley Act~~year=2002;location=United States
"""))
infer=G.infer
