# SPDX-License-Identifier: Apache-2.0
"""Defensive information-security concepts; no operational attack procedures."""
from mmlu_r30s_common import make_graph
G=make_graph("information_security_r31","""
confidentiality security objective^^security objective^protects data from unauthorized disclosure;restricts access to authorized recipients^function=prevent unauthorized disclosure
integrity security objective^^security objective^protects accuracy and completeness of information;prevents unauthorized alteration^function=preserve information correctness
availability security objective^^security objective^authorized users can access required services;resources remain usable when needed^function=maintain service accessibility
authentication^^security process^verifies claimed identity;checks credentials or proof of identity^function=verify identity
authorization^^security process^determines permitted actions after identity evaluation;enforces access policy^function=determine permitted access
accountability security^^security objective^actions traceable to responsible subject;records enable attribution and audit^function=attribute actions to subjects
nonrepudiation^^security objective^evidence binds actor to action;prevents plausible denial of documented transaction^function=provide evidence of action
least privilege^^security principle^subjects granted minimum necessary permissions;restricts excess access to resources^function=minimize granted privileges
separation of duties^^security principle^sensitive task requires multiple distinct responsibilities;individual cannot unilaterally complete whole controlled action^function=reduce unilateral misuse
defense in depth^^security architecture^multiple independent defensive layers;failure of one control does not remove all protection^function=provide layered protection
fail safe defaults^^security principle^access denied by default;permission granted only by affirmative authorization^characteristic=default deny
complete mediation^^security principle^every access request checked;cached decisions cannot bypass required authorization^function=verify every resource access
open design security^^security principle^security depends on keys rather than secrecy of design;mechanism can be publicly examined^characteristic=security independent of secrecy of design
security reference monitor^^security architecture^mediates subject object access;tamper-resistant always invoked decision mechanism^function=enforce access control
discretionary access control^dac security^access control model^resource owner assigns access rights;permissions subject to owner discretion^characteristic=owner controlled permissions
mandatory access control^mac security^access control model^centrally defined labels and clearance;owners cannot freely override policy^characteristic=central label policy
role based access control^rbac^access control model^permissions assigned to organizational roles;users receive access through role membership^characteristic=role derived access rights
attribute based access control^abac^access control model^attributes of subject object and context evaluated;policies express conditions on attributes^characteristic=attribute based decisions
access control list^acl security^authorization representation^resource has list of subjects and permissions;entries specify allowed access operations^component=subject permission entries
capability based access^^authorization representation^subject holds protected token referencing object;token conveys specific access rights^characteristic=authority encoded in capability
multifactor authentication^mfa^authentication mechanism^uses evidence from distinct factor categories;combines possession knowledge or inherence^characteristic=multiple distinct factors
single sign on^sso^authentication architecture^one authentication session grants multiple service access;centralized identity session reused^function=reduce repeated authentication
federated identity^^authentication architecture^identity assertion accepted across administrative domains;trust relation between identity and service providers^characteristic=cross domain identity trust
public key infrastructure^pki^trust infrastructure^certificates bind public keys to identities;certificate authorities issue and validate trust assertions^component=digital certificates;component=certificate authorities
digital certificate^^trust artifact^signed assertion of identity and public key;issuer signature establishes trust relationship^function=bind identity to public key
certificate authority^^trust role^issues digitally signed certificates;verifies identity according to issuance policy^product=digital certificates
message authentication code^^integrity mechanism^shared secret and message produce tag;recipient verifies integrity and shared key possession^function=authenticate message integrity
hash collision^^cryptographic property^two distinct inputs yield identical digest;same fixed length output despite different input values^characteristic=distinct input identical digest
salt in password hashing^^credential protection^unique random value included with password hash;prevents identical passwords sharing digest across accounts^function=reduce reuse of precomputed password hashes
key derivation function^kdf^cryptographic primitive^derives cryptographic key material from initial secret;uses defined parameters or context^function=derive cryptographic key material
authenticated encryption^^cryptographic primitive^encrypts message and produces authentication tag;provides confidentiality and integrity together^function=provide confidentiality and authenticated integrity
nonce^^cryptographic parameter^value intended for unique use in specified context;prevents inappropriate repetition of cryptographic operation^characteristic=single use value
security audit log^^defensive artifact^chronological event records;supports accountability and investigation of authorized monitoring^function=record traceable security events
intrusion detection system^ids security^defensive control^monitors system or network events;alerts on potentially malicious activity^function=detect suspicious events
intrusion prevention system^ips security^defensive control^monitors activity for policy violations;can block identified harmful traffic or actions^function=prevent detected malicious activity
network segmentation^^defensive architecture^divides network into zones;traffic boundaries restrict communication between segments^function=limit unauthorized lateral connectivity
firewall^^defensive control^filters network traffic according to policy;enforces permitted communication across boundary^function=enforce network traffic policy
zero trust architecture^^defensive architecture^explicit verification of each access;network location alone does not confer trust^characteristic=no implicit location based trust
patch management^^defensive process^identifies relevant software updates;tests and applies security corrections across assets^function=reduce known software vulnerabilities
vulnerability assessment^^defensive process^identifies and evaluates security weaknesses;prioritizes remediation based on exposure^function=identify and prioritize weaknesses
risk assessment security^^defensive process^evaluates threats vulnerabilities and asset consequences;estimates likelihood and impact^function=prioritize security risk
backup recovery testing^^resilience process^restoration performed from backup copies;verifies archived data can restore usable system^function=verify recovery capability
security incident response^^defensive process^organized handling of detected security incidents;containment eradication and restoration coordinated^function=manage and recover from incidents
security awareness training^^defensive control^educates users about security risks and responsibilities;promotes safe reporting and credential practices^function=improve security behavior
""")
infer=G.infer
