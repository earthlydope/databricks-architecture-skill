# Product catalogue: what could belong in the design

Use this as a completeness prompt: for each domain ask "do we need something here, and if not, why not?". Names are the **current** names as of 9 December 2026 (Databricks documentation and release notes); former names are in `scripts/catalogue.json` and `product-names.json`. **This is not evidence of status**: every product you use goes into the service register with a dated check, per cloud and region (`currency-check.md`). Maturity tags (GA, Beta, legacy ...) are those seen in the release notes on that date and are examples, not a status list.

## Table of contents
1. Platform, accounts and compute
2. Data engineering and ingestion
3. SQL, analytics and BI
4. Governance, security and observability
5. AI, agents and machine learning
6. Applications and operational data
7. Sharing and collaboration
8. Developer tools and automation
9. Administration, identity and networking
10. Cloud services around Databricks

## 1. Platform, accounts and compute
Data + AI Platform; Databricks account (account console, account-level URLs: Public Preview 9 Dec 2026); workspaces (including serverless workspaces); **control plane**, **classic compute plane** (in the customer's cloud account and network), **serverless compute plane** (Databricks-managed); Databricks Runtime (19, 18 LTS, 17.3 LTS, 16.4 LTS, 15.4 LTS listed 9 Dec 2026); Photon; Apache Spark; all-purpose compute and job compute; standard and dedicated access modes; SQL warehouses (serverless, pro, classic); serverless compute for notebooks, jobs and pipelines; Databricks AI Runtime for GPU work; Git folders; Catalog Explorer.
*Ask:* which plane runs which workload, why; serverless versus classic per workload (cost, network control, region availability); Runtime support dates; account and workspace layout.

## 2. Data engineering and ingestion
Lakeflow Connect (managed connectors for databases and applications; each connector is GA or Beta), Auto Loader, Zerobus Ingest, Structured Streaming, Lakeflow pipelines (Lakeflow Spark Declarative Pipelines; AUTO CDC; Lakeflow Pipelines Editor), Lakeflow Jobs, Lakeflow Designer (GA 16 Jun 2026), Delta Lake and Apache Iceberg tables, the medallion layering, change data capture, partner ingestion tools.
*Ask:* batch or streaming, latency target, idempotency and replays, schema evolution, quality expectations, where tables live, who owns each layer.

## 3. SQL, analytics and BI
Databricks SQL and SQL warehouses, AI/BI dashboards, Genie One (business-user entry point), Genie Agents (curated conversational data agents), Genie Code (AI assistant), metric views, Lakehouse Federation and catalogue federation (query external systems under Unity Catalog), BI tool connectors (Power BI, Tableau and others), ODBC and JDBC drivers.
*Ask:* concurrency and latency targets, warehouse sizing and type, semantic layer, row and column security, cost controls, who may use Genie Agents on which data.

## 4. Governance, security and observability
Unity Catalog (metastores, catalogs, schemas, tables, volumes, models, functions; access control; attribute-based access control, GA 28 Apr 2026), data classification, data profiling and data quality monitoring, lineage (including external lineage), system tables (billing, access, compute), audit logs, compliance security profile, serverless usage policies, Lakewatch (Beta, security-log ingestion and detections), Unity Gateway for AI governance.
*Ask:* single metastore per region and why; catalogue-to-workspace binding; who owns which catalogue; how access is requested and reviewed; where logs go; compliance standards in scope per region.

## 5. AI, agents and machine learning
Agent Bricks (umbrella; Knowledge Assistant and Supervisor Agent are legacy since 12 Oct 2026; Agent Bricks CLI for code agents), Genie Agents, Genie Code, Model Serving (custom models, Foundation Model APIs and external models), hosted foundation models (retired on a published schedule), Foundation Model Fine-tuning, Databricks Model Training, Databricks AI Search (formerly Vector Search), AI Functions (ai_query, ai_extract, ai_parse_document, ai_embed, ai_forecast ...), managed MCP servers, MLflow (tracing, evaluation, trace storage in Unity Catalog GA 16 Jul 2026), Feature Store, model registry in Unity Catalog, production monitoring, Unity Gateway (GA 4 Aug 2026; service policies and agent services Beta).
*Ask:* where inference runs (Geo and region; Designated Services), what data the model sees, which tools an agent can call, evaluation evidence, cost controls, model retirement plan. See `ai-security.md`.

## 6. Applications and operational data
Databricks Apps (compute sizing GA 28 Jan 2026), Lakebase (managed Postgres for OLTP; Change Data Feed, streaming sink GA 17 Nov 2026, Terraform GA 23 Nov 2026), synced tables, default storage.
*Ask:* which system is the system of record; sync direction and latency; OLTP sizing and recovery; app authentication and resource permissions.

## 7. Sharing and collaboration
OpenSharing (formerly Delta Sharing; open standard, native on Databricks), Databricks Marketplace, Clean Rooms, sharing of managed Iceberg tables and metric views (GA in 2026), Databricks-to-Databricks sharing.
*Ask:* who receives what, recipient authentication and token expiry, cross-region and cross-cloud sharing cost and residency, revocation.

## 8. Developer tools and automation
Databricks CLI, SDKs (Python, Java, Go and others), Terraform provider, Declarative Automation Bundles (formerly Databricks Asset Bundles), Databricks Connect, REST API, VS Code and IDE extensions, CI/CD patterns, Databricks Apps templates.
*Ask:* environments, promotion path, who deploys, secrets handling, identity of the deployment principal.

## 9. Administration, identity and networking
SCIM and identity provider integration, single sign-on, service principals, OAuth, personal access tokens (auto-scoping GA 7 Dec 2026), account and workspace admin roles, IP access lists, context-based ingress control (GA for workspaces public access 21 Jul 2026), private connectivity (AWS PrivateLink, Azure Private Link, GCP Private Service Connect), network connectivity configurations and serverless egress controls, customer-managed keys, workspace and account audit.
*Ask:* front-end, back-end and serverless connectivity per workspace; egress allow-lists; key management; break-glass admin access.

## 10. Cloud services around Databricks
Object storage (Amazon S3, Azure Data Lake Storage, Google Cloud Storage), identity and key services (IAM, KMS, Entra ID, Cloud KMS), networking (VPC or VNet, subnets, NAT, PrivateLink), streaming and messaging sources (Kinesis, Event Hubs, Kafka, Pub/Sub), databases and warehouses as sources, BI tools, orchestrators, monitoring. Draw them with the official cloud icons (`icons.md`).
