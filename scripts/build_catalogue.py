"""Regenerates catalogue.json: current Databricks product names, aliases, former names and categories.

    python3 build_catalogue.py            (after: python3 dbx_names.py refresh)

Columns of the table: name | category | aliases (;) | former names (;) | label-only aliases (;) | note
Aliases match anywhere in text (case-insensitive, whole words). Label-only aliases match a whole diagram label only, because short words such as
'workspace' would give false hits in prose. Former names are reported as outdated wording. Former names are also merged in from Databricks's own
rename table (references/product-names.json) for every entry whose name appears there.
Notes marked [v] were verified against the Databricks source named in references/research-log.md on 9 December 2026 (release-note date given);
unmarked facts are descriptions only. Status is never stored here: it belongs in the service register with a dated source and cloud/region."""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
NAMES = os.path.normpath(os.path.join(HERE, "..", "references", "product-names.json"))

T = r"""
Databricks Data + AI Platform|Platform|Data + AI Platform;Databricks platform|Databricks Lakehouse Platform;Lakehouse Platform;Databricks Data Intelligence Platform;Data Intelligence Platform||[v] Docs rename table (read 9 Dec 2026): current name "Data + AI Platform". The Databricks marketing site still used older wording (Delta Sharing) on the same date: the documentation wins.
Databricks account|Admin|account console;account-level||account|Holds workspaces, Unity Catalog metastores, users, groups and billing. Account-level URLs: Public Preview 9 Dec 2026 [v].
Workspace|Platform|Databricks workspace||workspace|An environment for notebooks, jobs, compute and data access. Serverless workspaces exist [v: deployment guide, 9 Dec 2026].
Control plane|Platform|Databricks control plane||control plane|Databricks-managed back end: web application, REST API, job scheduling [v: networking overview].
Classic compute plane|Compute|classic compute;classic compute plane||classic compute|Compute in the customer's own cloud account and network [v: networking overview].
Serverless compute plane|Compute|serverless compute;serverless compute plane;Serverless||serverless|Databricks-managed compute connected to customer resources through egress controls and private connectivity [v: networking overview].
Unity Catalog|Governance|UC;Unity Catalog metastore;metastore||Unity Catalog|Central data and AI governance for all workspaces. New accounts created after 18 Dec 2025 use Unity Catalog exclusively: no DBFS root or mounts, no Hive metastore, no no-isolation shared compute [v: 19 Dec 2025 release note].
Catalog Explorer|Governance|||Data Explorer|
Delta Lake|Data engineering|Delta tables;Delta table|Databricks Delta||
Apache Iceberg tables|Data engineering|Iceberg;managed Iceberg tables;Iceberg tables|||[v] Sharing managed Iceberg tables GA 14 Aug 2026.
Apache Spark|Data engineering|Spark|||
Photon|Compute|||Delta Engine|
Databricks Runtime|Compute|DBR;Databricks Runtime version|||[v] Docs list DBR 19, 18 LTS, 17.3 LTS, 16.4 LTS, 15.4 LTS as latest (read 9 Dec 2026). LTS support ends three years after GA; end of life about six months after end of support.
All-purpose compute|Compute|||Interactive cluster|
Job compute|Compute|||Automated cluster|
Standard access mode|Compute|||Shared access mode|
Dedicated access mode|Compute|||Single user access mode|
SQL warehouse|Compute|SQL warehouses;serverless SQL warehouse;serverless SQL warehouses|SQL endpoint||
Git folders|Developer tools|||Databricks Repos|
Databricks AI Runtime|AI and ML|AI Runtime;AIR||serverless GPU|[v] 13 Oct 2026 release note: Databricks AI Runtime SDK replaces `serverless_gpu`.
Lakeflow Connect|Data engineering|Lakeflow Connect connectors;managed connectors|||Managed ingestion connectors for enterprise applications and databases, governed by Unity Catalog; individual connectors are GA or Beta (for example TeamDesk Beta 8 Dec 2026, SFTP GA 22 Jul 2026) [v].
Lakeflow pipelines|Data engineering|Lakeflow pipeline;pipelines;Lakeflow Spark Declarative Pipelines;Spark Declarative Pipelines|Delta Live Tables;DLT;Lakeflow Declarative Pipelines||[v] Docs rename table (9 Dec 2026): current name "Lakeflow pipeline". The 12 Nov 2025 release note announced "Lakeflow Spark Declarative Pipelines" (renamed from Lakeflow Declarative Pipelines). Both appear in current material: say which one you use.
Lakeflow Jobs|Data engineering|Jobs;Lakeflow Job|Databricks Workflows;Databricks Jobs||
Lakeflow Designer|Data engineering|Designer|||[v] Public Preview 22 Apr 2026; GA 16 Jun 2026 (visual no-code data preparation, governed by Unity Catalog).
Auto Loader|Data engineering|||Auto Loader|
Zerobus Ingest|Data engineering|Zerobus||Zerobus|[v] Zerobus Ingest into streaming tables GA 26 Aug 2026.
Structured Streaming|Data engineering||||
AUTO CDC|Data engineering|||APPLY CHANGES|
Lakeflow Pipelines Editor|Data engineering|||Multi-file editor|
Databricks SQL|SQL and analytics|DBSQL|SQL Analytics||
AI/BI dashboards|SQL and analytics|AI/BI dashboard|Lakeview||
Genie One|SQL and analytics||Databricks One|Genie One|[v] Docs rename table (9 Dec 2026). Release notes: "Databricks One renamed to Genie" (27 Apr 2026), then "Genie renamed to Genie One" (9 Jun 2026): three names in two months, so ask which one the audience knows. Free usage of Genie One and Genie Agents extended through 31 Jan 2027 (3 Aug 2026 release note).
Genie Agents|AI and ML|Genie Agent|Genie Spaces|Genie Agents|[v] 8 Jul 2026 release note: "Genie Spaces are now called Genie Agents"; capabilities unchanged.
Genie Code|AI and ML|||Databricks Assistant|[v] 11 Mar 2026 release note: "Databricks Assistant is now Genie Code"; Agent mode GA the same day; full-page Genie Code GA 4 Aug 2026.
Genie Migrate|AI and ML|||agentic code converter|[v] GA for SQL conversion 15 Oct 2026.
Metric views|SQL and analytics|metric view||metric views|[v] Publishing to Power BI GA 8 Dec 2026; sharing metric views with OpenSharing GA 24 Sep 2026.
Lakehouse Federation|SQL and analytics|query federation;catalog federation;federated queries|||
Databricks Marketplace|Sharing|Marketplace|||
Data classification|Governance|Data Classification|||[v] Processes Japan workspace data within Japan since 8 Dec 2026.
Data profiling|Governance|||Lakehouse Monitoring|[v] Docs rename table (9 Dec 2026).
Data quality monitoring|Governance|anomaly detection|||
Attribute-based access control|Governance|ABAC||ABAC|[v] GA 28 Apr 2026.
External lineage|Governance|||Bring Your Own Lineage|[v] GA 8 Jun 2026.
System tables|Governance|system.billing;system.access|||[v] Attributed cost system table (`system.billing.attributed_cost`) is in Beta (8 Dec 2026).
Lakewatch|Governance||||[v] Beta since 9 Nov 2026: ingest security logs into governed tables, run detection rules, investigate and respond to alerts. Do not draw it as GA.
Compliance security profile|Governance|enhanced security and compliance|||
Unity Gateway|AI and ML|AI governance gateway|AI Gateway;Unity AI Gateway;Mosaic AI Gateway||[v] GA 4 Aug 2026; some capabilities (service policies, agent services) remain Beta. Governs model, MCP and agent services; part of Unity Catalog.
Serverless usage policy|Admin|||Serverless budget policy|
Context-based ingress control|Admin|||| [v] GA for workspaces public access 21 Jul 2026.
AWS PrivateLink|Admin|PrivateLink|||Databricks front-end and back-end private connectivity on AWS [v: networking overview].
Network connectivity configuration|Admin|NCC||NCC|
Agent Bricks|AI and ML|||Agent Bricks|[v] Since 27 Mar 2026 the Agent Bricks page is the umbrella for all Databricks AI capabilities.
Knowledge Assistant|AI and ML|||Knowledge Assistant|[v] GA 13 Jan 2026; **legacy** since 12 Oct 2026 (recommended: Agent Bricks CLI for code agents, Genie Agents for no-code).
Supervisor Agent|AI and ML|||Multi-Agent Supervisor|[v] Renamed 5 Feb 2026, GA 10 Feb 2026, **legacy** since 12 Oct 2026.
Agent Bricks CLI|AI and ML||||[v] Named in the 12 Oct 2026 release note as the recommended route for new agents written in code.
Model Serving|AI and ML|serving endpoint;serving endpoints|Mosaic AI Model Serving;Serverless Real-Time Inference||
Foundation Model APIs|AI and ML|Foundation Model API;Databricks-hosted models|||[v] Hosted models are retired on a published schedule (for example Claude Sonnet 4.5 on 15 Mar 2027, GPT-5 and GPT-5 mini on 11 Dec 2026, Gemini 3.7 Flash on 14 Jan 2027, per release notes of 17 to 23 Nov 2026): check the model, not the product.
Foundation Model Fine-tuning|AI and ML|||Foundation Model Training|
Databricks Model Training|AI and ML|||Mosaic AI Model Training|
Databricks AI Search|AI and ML|AI Search;AI Search index|Mosaic AI Vector Search;Databricks Vector Search;Vector Search||[v] Renamed 1 Jun 2026 (full-text indexes need no vectors); AI Search High QPS GA 15 Jul 2026.
AI Functions|AI and ML|ai_query;ai_extract;ai_parse_document;ai_classify;ai_embed|||[v] ai_parse_document GA 16 Apr 2026; AI Functions REST API GA 27 Aug 2026; ai_embed Beta 24 Nov 2026.
Managed MCP servers|AI and ML|MCP servers;managed MCP|||[v] Public Preview on 27 Jan 2026; check the current release note.
MLflow|AI and ML|MLflow tracing;MLflow experiments|||[v] MLflow trace storage in Unity Catalog GA 16 Jul 2026.
Feature Store|AI and ML|Databricks Feature Store|||
Production monitoring|AI and ML|||Lakehouse Monitoring for GenAI|
Databricks Apps|Apps and operational data|Apps|||[v] Compute sizing GA 28 Jan 2026.
Lakebase|Apps and operational data|Lakebase Postgres;Databricks Lakebase|||[v] Managed Postgres for OLTP; streaming sink GA 17 Nov 2026; Terraform resources GA 23 Nov 2026; available in three more regions 20 Nov 2026; Postgres migration into Lakebase Beta 24 Nov 2026.
Lakebase Change Data Feed|Apps and operational data|||Lakehouse sync|[v] Docs rename table.
Lakebase Insights|Apps and operational data|||Lakebase Advanced Postgres Telemetry|[v] Docs rename table.
OpenSharing|Sharing|Open sharing|Delta Sharing||[v] 10 Jun 2026 release note: "Delta Sharing is now OpenSharing" (open standard, on GitHub and native on Databricks).
Clean Rooms|Sharing|Databricks Clean Rooms|||
Declarative Automation Bundles|Developer tools|DABs;bundles|Databricks Asset Bundles;Asset Bundles||[v] Renamed 16 Mar 2026.
Databricks CLI|Developer tools|||Databricks CLI|
Databricks SDKs|Developer tools|Databricks SDK|||
Databricks Connect|Developer tools|||Databricks Connect|
Databricks Terraform provider|Developer tools|Terraform provider|||
Databricks ODBC Driver|Developer tools|||Simba Spark ODBC Driver|[v] Renamed 25 Feb 2026.
Legacy features (DBFS root, Hive metastore, no-isolation shared compute)|Governance|Hive metastore;DBFS root;DBFS mounts;no-isolation shared compute|||[v] Not available to accounts created after 18 Dec 2025; existing accounts can disable them with the Disable legacy features setting.
"""

CAT = {}


def sp(s):
    return [x.strip() for x in s.split(";") if x.strip()]


def main():
    names = json.load(open(NAMES))["names"] if os.path.exists(NAMES) else []
    table = {re.sub(r"[^a-z0-9+]", "", r["current"].lower()): r for r in names}
    out = []
    for line in T.strip().splitlines():
        name, cat, al, old, lab, note = [c.strip() for c in (line.split("|") + [""] * 6)[:6]]
        former = sp(old)
        r = table.get(re.sub(r"[^a-z0-9+]", "", name.lower()))
        if r:
            for f in r["former"]:
                if f not in former:
                    former.append(f)
        out.append({"name": name, "category": cat, "aliases": sp(al), "old_names": former, "label_aliases": sp(lab), "note": note, "curated": True})
    # rename-table entries that have no catalogue row still make useful detection rows
    nz = lambda x: re.sub(r"[^a-z0-9+]", "", x.lower())
    have = set()
    for o in out:
        for n in [o["name"]] + o["aliases"]:
            have |= {nz(n), nz(n).removeprefix("databricks"), nz(n) + "s", nz(n).rstrip("s")}
    for r in names:
        k = nz(r["current"])
        if k not in have and k.removeprefix("databricks") not in have:
            out.append({"name": r["current"], "category": "Other renamed", "aliases": [], "old_names": r["former"], "label_aliases": [],
                        "note": "From Databricks's rename table; no catalogue description.", "curated": False})
    p = os.path.join(HERE, "catalogue.json")
    with open(p, "w") as f:
        json.dump({"note": "Current Databricks product names with aliases and former names, as of the dates in references/research-log.md. Status is NOT recorded here: see the service register.",
                   "names_fetched_on": json.load(open(NAMES))["fetched_on"] if os.path.exists(NAMES) else "", "services": out}, f, indent=1)
    print(f"wrote {p}: {len(out)} entries ({sum(1 for o in out if o['curated'])} curated)")


main()
