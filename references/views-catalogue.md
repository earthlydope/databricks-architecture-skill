# Views catalogue: which diagrams to draw and what each must show

Each view answers one question for one audience. A view is **complete** when every item in its "must show" list is present or explicitly marked "not applicable, because ...". Depth per level is in `review-checklists.md`; patterns are in `patterns.md`.

## Table of contents
1. Context (L0)
2. Business-technology (L1)
3. Solution / data flow (L2)
4. Account, workspace and Unity Catalog topology
5. Networking and connectivity
6. Identity and access
7. Data architecture and lifecycle
8. Security and compliance
9. AI and agents (including AI security)
10. Governance and operating model
11. Resilience and disaster recovery
12. Operations, CI/CD and cost
13. Choosing the set

## 1. Context (L0)
Question: what is inside the boundary and what crosses it? Must show: the platform as one box; source systems, consumers, partners, identity provider; each crossing labelled with what flows; ownership boundaries (Databricks-managed, customer cloud account, third party); read-only versus read-write; the cloud and region(s).

## 2. Business-technology (L1)
Question: which outcomes does each capability serve? Must show: outcomes and measures, the value stream, the capability per stage, the users, the Databricks products that deliver it, one worked example.

## 3. Solution / data flow (L2)
Question: how does data move from source to consumer? Use Databricks's swim lanes: Source, Ingest, Transform, Query/Process, Serve, Analysis, Storage; plus Collaboration and Integrate where used (see `diagram-standards.md`). Must show: each product with its role; flow numbers and a data-flow key; the governance band (Unity Catalog and observability); which compute (serverless or classic) runs each stage. Sample 2.

## 4. Account, workspace and Unity Catalog topology
Question: how is the estate organised for ownership and isolation? (Databricks deployment guide phases 1 to 3.) Must show: the Databricks account; workspaces and their purpose (by environment, business unit or data domain); metastore per region and the catalogues in it; catalogue-to-workspace bindings; storage locations and credentials (managed storage, external locations); which teams own what. Mark where serverless workspaces are used.

## 5. Networking and connectivity
Question: how do users, compute and data reach each other, privately? Databricks networking has three connection points (networking overview, read 9 Dec 2026): **users and applications to Databricks** (private connectivity, context-based ingress control, IP access lists); **control plane to classic compute plane** (compute in your own network, control traffic on private networking); **serverless compute plane to your resources** (egress controls, private connectivity, firewall configuration). Must show: those three paths; network ranges and subnets of classic compute; private endpoints and DNS; egress allow-lists and what the destinations are; data transfer and connectivity costs where relevant; the second region's network. Sample 1 is the L2 topology; this view adds the details.

## 6. Identity and access
Question: who and what signs in, with which rights? Must show: identity provider, SSO and SCIM provisioning; groups; account and workspace admin roles; service principals and OAuth for automation and apps; personal access tokens policy; Unity Catalog privileges by group and catalogue (and attribute-based rules where used); credentials for cloud storage; for agents and apps, the identity each runs with.

## 7. Data architecture and lifecycle
Question: where is data stored, classified, retained, governed and deleted? Must show: data domains and the system of record; layers (medallion) and table formats (Delta, Iceberg); managed versus external storage; classification and tagging (data classification); lineage and quality monitoring; retention and deletion; encryption and key management; sharing out (OpenSharing, Marketplace, Clean Rooms); data residency and Geo.

## 8. Security and compliance
Question: what protects each layer, and how is an attack detected and answered? Must show: controls per layer (identity, network, compute, data, application); compliance security profile and standards in scope; customer-managed keys; audit and system tables; where security logs go (Lakewatch is Beta: say so; or a SIEM); incident path; the Databricks shared-responsibility split.

## 9. AI and agents
Question: what AI assets exist, what can go wrong, what stops it? See `ai-security.md`. Must show: models and endpoints (hosted, external, custom) with region and retirement date; knowledge sources and AI Search indexes; agents and their tools (MCP servers, functions, Genie Agents); Unity Gateway policies; evaluation and monitoring; human approval points; cost controls.

## 10. Governance and operating model
Question: how is the estate kept compliant, affordable and well run? Must show: who approves what; catalogue ownership; access request and review; tagging and cost allocation (system tables, serverless usage policies); data and AI governance bodies; change and release governance; preview-feature policy (who may enable Beta features).

## 11. Resilience and disaster recovery
Question: what happens when a zone, region or Databricks service fails, and how fast do we recover? Must show: what is regional (control plane, workspaces) versus data in your cloud storage; replication of data and metadata; workspace and configuration recovery as code (bundles, Terraform); second region plan; RTO and RPO per component; what is not recovered automatically; test schedule. (Databricks's deployment guide covers disaster recovery in its final phases.)

## 12. Operations, CI/CD and cost
Question: how is it run, changed and kept affordable? Must show: environments and promotion path; deployment with Declarative Automation Bundles or Terraform; monitoring and alerting; job and pipeline failure handling; Runtime upgrade policy; compute policies and budgets; cost drivers (DBUs by product and compute type, cloud costs, serverless networking charges); attributed cost reporting (the attributed cost system table is Beta).

## 13. Choosing the set

| Situation | Minimum views |
|---|---|
| Bid with a page limit | L2, topology, networking, security, AI (if used), resilience |
| Design authority review | All views |
| Security review | Context, topology, networking, identity, security, AI |
| New platform | Topology, networking, identity, governance, operations (deployment guide phases 1 to 10) |
| Migration | Context, L2 (before and after), data lifecycle, operations |

Record which views were left out and why.
