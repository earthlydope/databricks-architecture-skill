# Review checklists: completeness, correctness, depth

Use these after drawing, and before any document leaves the team. Record every "no" in the gap register with a severity and a fix.

## Table of contents
1. Completeness
2. Correctness
3. Technical depth (what "enough" means per view)
4. Readability
5. Severity guide

## 1. Completeness

### 1.1 Databricks well-architected framework (https://docs.databricks.com/aws/en/lakehouse-architecture/well-architected.html, read 9 December 2026)
Seven pillars. Five are shared with the cloud frameworks (the Databricks framework says the AWS Well-Architected principles still apply and it extends them); two are Databricks-specific.

| Pillar | Principles stated by Databricks | Ask of the design |
|---|---|---|
| Data and AI governance (Databricks-specific) | Unify data and AI management; unify data and AI security; establish data quality standards | One catalogue model (Unity Catalog); who can see what and who accessed what; quality expectations and monitoring |
| Interoperability and usability (Databricks-specific) | consistent experience for all personas; open interfaces to other systems and clouds; secure flow to partners | Open formats and APIs, integration points, sharing, multi-cloud consistency |
| Operational excellence | (pillar: all operations processes that keep Databricks running in production) | Infrastructure as code, deployment safety, monitoring, runbooks, on-call |
| Security, privacy and compliance | Least-privilege identity and access; protect data in transit and at rest; secure the network and endpoints; review the shared-responsibility model; meet compliance and privacy requirements; monitor system security | Identity, keys, network, compliance profile, audit |
| Reliability | Design for failure; manage data quality; design for autoscaling; test recovery procedures; automate deployments and workloads; monitor systems and workloads | Failure modes, recovery tests, quality gates, autoscaling limits |
| Performance efficiency | (pillar: ability of a system to adapt to changes in load) | Compute choice and sizing, table layout, caching, concurrency targets |
| Cost optimization | Choose optimal resources; dynamically allocate resources; monitor and control cost; design cost-effective workloads | Serverless versus classic, autoscaling, budgets, usage attribution |

Also check the AWS (or Azure, GCP) Well-Architected Framework for the cloud services around Databricks (`../AWS Architecture/references/review-checklists.md` when that skill is installed).

### 1.2 Production planning: the ten phases (https://docs.databricks.com/aws/en/lakehouse-architecture/deployment-guide/index.html)
Account; workspace strategy; Unity Catalog; network; storage; Delta Lake; infrastructure as code; compute; observability; high availability and disaster recovery. For a new platform, each phase needs a decision recorded.

### 1.3 The views
Each view in `views-catalogue.md` is present, or left out with a reason.

### 1.4 Requirements trace
Every non-functional requirement (latency, freshness, availability, recovery, retention, security, residency) maps to a product, a configuration and a measure. Every functional capability maps to a product. Anything uncovered is in the gap register.

### 1.5 Lifecycle
Build, onboarding, run, change, exit (data export, handover, deletion) are addressed.

## 2. Correctness

- **Currency:** every product and feature has a dated row in the service register for the chosen **cloud and region**; no "Unknown" left unflagged; nothing legacy, deprecated or past end of support in a new design; no Beta or Private Preview on a production path without a decision; current names only (`dbx_names.py check`, `consistency_check.py`).
- **Cloud and region:** the feature exists on the chosen cloud and in the chosen region (examples from the AWS regional table of 9 Dec 2026: Lakebase is not available in `us-west-1` or `us-gov-west-1`; Databricks Apps not in `ap-southeast-3` or `us-west-1`; serverless compute in `us-gov-west-1` is Public Preview, see `regions.md`).
- **Compute plane logic:** every workload names its compute and plane; serverless workloads that need to reach private resources have the connectivity the design assumes (egress controls, private connectivity); classic workloads have the subnets and rules the diagram shows.
- **Unity Catalog logic:** one metastore per region as drawn; catalogues bound to the right workspaces; storage credentials and external locations cover every table path; no legacy paths (DBFS root, Hive metastore) for accounts created after 18 Dec 2025.
- **Identity logic:** every automated caller (jobs, pipelines, apps, agents) names its principal and permissions; no shared personal tokens.
- **Data residency:** Designated Services and Geos are considered (`regions.md`); cross-Geo processing is on or off deliberately.
- **Numbers add up:** latency and freshness budgets, DBU-based cost estimates (including serverless and cloud costs), storage and retention.
- **Words match pictures:** `consistency_check.py` reports no unexplained product and no undrawn one.
- **Claims have evidence:** "GA", "available in <region>", SLA and compliance statements each have a source in the register.

## 3. Technical depth: what "enough" means

| View | Enough detail means |
|---|---|
| L0 / L1 | Names, owners, directions, business events |
| L2 data flow | Every product with its role; lanes; compute type; flow numbers; governance band; cloud and region |
| Topology | Account, workspaces, metastore per region, catalogues, bindings, storage locations, owners |
| Networking | Three connection paths; ranges; private connectivity; DNS; egress rules; per-region availability of each networking feature |
| Identity | Provider, SCIM, groups, roles, service principals, token policy, Unity Catalog grants |
| Security | Control per layer; compliance standard per region; keys; audit; incident path |
| Data | System of record; layers; formats; retention; classification; lineage; sharing |
| AI | Assets, threats with framework IDs, Gateway policies, evaluation, approval, region and retirement date of each model |
| Resilience | Per-component RTO and RPO; what is recovered by code; second-region plan; test schedule |
| Operations | Environments, promotion, deployment tool, monitoring, Runtime policy, budgets |

A design is too shallow when a reviewer must ask "serverless or classic?", "which region and is the feature there?", "how does that job authenticate?" or "what happens if that model is retired?" and the pages cannot answer.

## 4. Readability (see `diagram-standards.md`)
Title states the answer; at most about 30 tiles; 12 pt text; key and footer present; trust boundaries drawn; one name per component; `drawio_lint.py` shows no high findings.

## 5. Severity guide

| Severity | Meaning | Examples |
|---|---|---|
| High | Could cost marks, fail a test, or make the design not work | A Beta feature on a production path presented as GA; a feature not available in the chosen region; a legacy or past-support product in a new design; a former product name throughout; serverless access to private data without the connectivity to do it |
| Medium | A knowledgeable reviewer will ask; weakens confidence | No metastore or catalogue layout; no compute plane named; no model retirement plan; regional availability unconfirmed |
| Low | Polish | Inconsistent label wording; product-name date missing from the footer |
