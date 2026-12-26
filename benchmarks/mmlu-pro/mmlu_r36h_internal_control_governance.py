# SPDX-License-Identifier: Apache-2.0
"""Independent typed human and social domain facts: internal control governance."""
from mmlu_knowledge_relations import KnowledgeGraph,concept_rows,entity_rows
G=KnowledgeGraph("r36h_internal_control_governance",concept_rows("""
control environment~~organizational control and governance mechanisms~ethical tone governance oversight and authority structures shape control system;foundation influences other internal control components~function=support organizational commitment to reliable controls
preventive control~~organizational control and governance mechanisms~action occurs before undesired event or transaction completion;authorization barrier reduces occurrence probability~function=avoid specified error before execution
detective control~~organizational control and governance mechanisms~review occurs after event or data processing;exceptions are identified for investigation~function=find failures after occurrence
corrective control~~organizational control and governance mechanisms~identified incident or error triggers remediation;operation or record is restored and cause addressed~function=respond to detected deviations
compensating control~~organizational control and governance mechanisms~alternative mechanism addresses risk when primary control unavailable;combined coverage offsets otherwise unmitigated exposure~function=maintain assurance despite constrained control design
management override control risk~~organizational control and governance mechanisms~person with authority bypasses established restrictions;ordinary segregation controls may be ineffective against leadership abuse~function=identify governance exposure from privileged intervention
three lines model~~organizational control and governance mechanisms~operational management owns risk management;independent internal audit assures governance processes with oversight roles distinguished~function=clarify organizational assurance responsibilities
control self assessment~~organizational control and governance mechanisms~process owners evaluate control operation and risks themselves;results inform assurance and corrective planning~function=engage operational personnel in control evaluation
risk appetite statement~~organizational control and governance mechanisms~organization declares types and amounts of risk willing to pursue or retain;decision boundaries align with objectives~function=guide aggregate risk taking
risk tolerance threshold~~organizational control and governance mechanisms~specific acceptable variation from performance or risk objective is defined;breach may trigger management response~function=convert broad appetite to operating limits
control walkthrough~~organizational control and governance mechanisms~transaction is traced from initiation through recording and reporting;observed steps verify understanding of process and controls~function=establish design and implementation understanding
access recertification~~organizational control and governance mechanisms~existing user privileges are periodically reviewed by accountable owners;unnecessary or unauthorized rights are removed~function=maintain appropriate access over time
maker checker principle~~organizational control and governance mechanisms~initiating transaction and independently approving it are assigned separately;single actor cannot complete controlled action alone~function=enforce dual review of transactions
"""),entity_rows("""

"""))
infer=G.infer
