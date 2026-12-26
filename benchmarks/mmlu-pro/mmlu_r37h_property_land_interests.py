# SPDX-License-Identifier: Apache-2.0
"""Independent typed human/social domain facts: property land interests."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r37h_property_land_interests",concept_rows("""
leasehold reversion~~law of property interests~grantor retains interest returning to possession after lease expires;duration of tenant estate limits current possession~function=identify landlord residual title after lease
remainderman interest~~law of property interests~future property interest becomes possessory after prior estate ends as defined;holder's enjoyment is postponed under instrument~function=identify future interest following earlier estate
covenant running with land~~law of property interests~property promise binds qualifying successors under governing rules;burden or benefit follows land interest~function=enforce continuing land related obligations
servitude~~law of property interests~legal arrangement confers use benefit or imposes land related obligation;effect can extend beyond original contracting parties~function=describe durable limited property relationship
adverse possession doctrine~~law of property interests~qualifying possession can result in title after prescribed period;conditions vary by jurisdiction and often require open continuous hostile possession~function=resolve prolonged possession and title conflict
fixture doctrine~~law of property interests~personal property attached to land may acquire real property character;degree purpose and intention of attachment guide classification~function=distinguish realty from movable goods
license to occupy~~law of property interests~permission allows specified use of land without necessarily transferring proprietary estate;revocability depends on governing relationship~function=authorize limited occupation by permission
partition remedy~~law of property interests~co ownership is dissolved through physical division or sale;distribution allocates resulting property or proceeds~function=resolve shared ownership conflicts
"""),entity_rows("""

"""))
infer=G.infer
