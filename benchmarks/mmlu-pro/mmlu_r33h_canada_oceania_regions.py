# SPDX-License-Identifier: Apache-2.0
"""Administrative regions and regional capitals in Canada and Oceania."""
from mmlu_knowledge_relations import KnowledgeGraph,entity
ROWS="""
Alberta|Edmonton|Canada
British Columbia|Victoria|Canada
Manitoba|Winnipeg|Canada
New Brunswick|Fredericton|Canada
Newfoundland and Labrador|Saint John's|Canada
Nova Scotia|Halifax|Canada
Ontario|Toronto|Canada
Prince Edward Island|Charlottetown|Canada
Quebec Province|Quebec City|Canada
Saskatchewan|Regina|Canada
Yukon|Whitehorse|Canada
Northwest Territories|Yellowknife|Canada
Nunavut|Iqaluit|Canada
New South Wales|Sydney|Australia
Queensland|Brisbane|Australia
South Australia|Adelaide|Australia
Tasmania|Hobart|Australia
Victoria State|Melbourne|Australia
Western Australia|Perth|Australia
Northern Territory|Darwin|Australia
Australian Capital Territory|Canberra|Australia
"""
G=KnowledgeGraph("r33h_canada_oceania_regions",(),tuple(entity(n,capital=c,location=l) for n,c,l in (x.split("|") for x in ROWS.strip().splitlines())))
infer=G.infer
