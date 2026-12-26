# SPDX-License-Identifier: Apache-2.0
"""Indian states and union territories, stable government seats."""
from mmlu_knowledge_relations import KnowledgeGraph,entity
ROWS="""
Arunachal Pradesh|Itanagar
Assam|Dispur
Bihar|Patna
Chhattisgarh|Raipur
Goa|Panaji
Gujarat|Gandhinagar
Haryana|Chandigarh
Jharkhand|Ranchi
Karnataka|Bengaluru
Kerala|Thiruvananthapuram
Madhya Pradesh|Bhopal
Maharashtra|Mumbai
Manipur|Imphal
Meghalaya|Shillong
Mizoram|Aizawl
Nagaland|Kohima
Odisha|Bhubaneswar
Punjab State|Chandigarh
Rajasthan|Jaipur
Sikkim|Gangtok
Tamil Nadu|Chennai
Telangana|Hyderabad
Tripura|Agartala
Uttar Pradesh|Lucknow
West Bengal|Kolkata
Andaman and Nicobar Islands|Sri Vijaya Puram
Chandigarh Territory|Chandigarh
Lakshadweep|Kavaratti
Puducherry Territory|Puducherry
Dadra and Nagar Haveli and Daman and Diu|Daman
"""
G=KnowledgeGraph("r33h_india_states",(),tuple(entity(n,seat=c,location="India") for n,c in (x.split("|") for x in ROWS.strip().splitlines())))
infer=G.infer
