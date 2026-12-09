# Common architecture patterns on Databricks

Starting points, not designs: each pattern names the building blocks, the view it belongs on, and what to check. Product names are current as of 9 December 2026; **every product and feature still needs a dated status, cloud and region check** (`currency-check.md`). Sources: the Databricks reference architectures page (https://docs.databricks.com/aws/en/lakehouse-architecture/reference.html) and the release notes. Sample diagrams are in `assets/samples/`.

## 1. Lakehouse: ingest, transform, serve (medallion)
Sources land through Lakeflow Connect (managed connectors for enterprise applications and databases, governed by Unity Catalog and powered by serverless compute and pipelines), Auto Loader (files in cloud storage), Zerobus Ingest or Structured Streaming (events), or partner tools. Lakeflow pipelines build bronze, silver and gold tables (Delta, or Apache Iceberg), orchestrated by Lakeflow Jobs. Gold tables are served by SQL warehouses, Model Serving, Lakebase and Databricks Apps. Unity Catalog governs everything; system tables give observability.
Diagram: sample 2 (`sample-2-lakehouse-flow.*`). Views: L2, data lifecycle.
Check: batch or streaming per feed; quality expectations; table format; compute type per stage (serverless or classic); connector maturity (each Lakeflow Connect connector is GA or Beta); where storage lives.

## 2. Platform topology: control plane, classic and serverless compute, storage
The control plane is Databricks-managed. Classic compute runs in the customer's cloud account and network; serverless compute runs in a Databricks-managed compute plane and reaches customer resources through egress controls, private connectivity and firewall configuration. Customer data stays in customer storage governed by Unity Catalog.
Diagram: sample 1 (`sample-1-platform-topology.*`). Views: topology, networking.
Check: three connection paths (users to Databricks, control plane to classic compute, serverless to your resources); per-region availability of each networking feature (`regions.md`); networking costs (Databricks charges when serverless workloads connect to customer resources and when performance-intensive services egress data across regions).

## 3. Multi-workspace estate with Unity Catalog
One Databricks account; workspaces per environment or business unit; a metastore per region with catalogues bound to workspaces; storage credentials and external locations; groups and service principals provisioned from the identity provider. Follow the deployment-guide phases (account, workspace strategy, Unity Catalog, network, storage, Delta Lake, IaC, compute, observability, HA and DR).
Check: catalogue ownership and bindings; no DBFS root or Hive metastore for accounts created after 18 Dec 2025; naming and tagging; promotion path.

## 4. Real-time and operational serving
Lakebase (managed Postgres for OLTP) next to the lakehouse: synced tables and a Change Data Feed (formerly Lakehouse sync) move data between Postgres and Delta; a Lakebase streaming sink was GA on 17 Nov 2026; Databricks Apps serve custom interfaces over Lakebase or SQL. Model Serving provides real-time endpoints.
Check: system of record; sync direction and lag; OLTP recovery; Lakebase availability in the region (not in `us-west-1`, `us-gov-west-1` on 9 Dec 2026); app identity and resource permissions.

## 5. Agents and conversational analytics
Genie One (business entry point) and Genie Agents (curated agents over governed data; formerly Genie Spaces) for no-code; Agent Bricks CLI and Databricks Apps or Model Serving for agents written in code; AI Search indexes (formerly Vector Search) for retrieval; managed MCP servers for tools; Unity Gateway for model, MCP and agent governance; MLflow tracing and evaluation. Knowledge Assistant and Supervisor Agent are legacy since 12 Oct 2026.
Check: `ai-security.md`; region and Geo of inference; Beta parts (Unity Gateway service policies and agent services); model retirement plan.

## 6. Secure sharing and collaboration
OpenSharing (formerly Delta Sharing) to share tables, views, metric views, managed Iceberg tables and other assets with recipients on or off Databricks; Databricks Marketplace for exchange; Clean Rooms for joint analysis without exposing raw data.
Check: recipient type and authentication; token expiry changes (release notes of November 2026 move the latest automatic expiration date for legacy open-recipient tokens to 25 Feb 2027); cross-region and cross-cloud residency and cost; revocation.

## 7. Federation instead of copying
Lakehouse Federation queries external relational sources under Unity Catalog without ETL; catalogue federation brings external Hive metastore or AWS Glue catalogues under Unity Catalog control.
Check: pushdown limits and latency; source load; credentials; when to ingest instead.

## 8. Migration to Databricks
Genie Migrate (formerly the agentic code converter) reached GA for SQL conversion on 15 Oct 2026; Lakeflow Connect and Lakehouse Federation move or reach data; Declarative Automation Bundles and Terraform rebuild jobs as code.
Check: scope of conversion; validation of results; cut-over plan; parallel-run cost.

## 9. Resilience and disaster recovery
Data sits in customer cloud storage; workspaces, jobs and configuration should be recoverable as code. Databricks's deployment guide ends with a high-availability and disaster-recovery phase. Design the second region's workspace, metastore and network, replicate data and metadata, and test.
Check: RTO and RPO per component; what is regional; second-region feature availability (a feature missing in the second region breaks the plan); recovery runbook and last test date.
