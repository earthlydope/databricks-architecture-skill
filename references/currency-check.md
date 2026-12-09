# Currency check: is each product current, available in-cloud and in-region, and named correctly today?

Databricks status is per **feature, cloud and region**, and it changes weekly: the documentation feed carried about 1,800 release-note items between 15 January 2025 and 9 December 2026 (about 1,000 of them from October 2025 on). Products were renamed repeatedly in 2026. This file says where to look, how to record it, and which changes to re-check every time.

## 1. Procedure

1. Get today's date: `python3 scripts/asof.py`. Write it on everything as the as-of date.
2. Refresh the rename table: `python3 scripts/dbx_names.py refresh`.
3. List every product, feature, cloud and region in the design (`service_register.py init`). Split products into the features you rely on ("Lakebase streaming sink" separately from "Lakebase", "Unity Gateway service policies" separately from "Unity Gateway", "Genie Agents" separately from "Genie One").
4. For each row run `python3 scripts/dbx_lookup.py "<product or feature>"` (add `--since YYYY-MM-DD`, or `--cloud gcp`). It reads the Databricks release-notes feed and the rename table. Then open the documentation page and the **regional availability** pages: release notes alone do not prove availability in your region.
5. Record status (GA, Public Preview, Beta, Private Preview, Experimental, Legacy, Deprecated, End of Support, End of Life, Unknown), the exact feature, cloud, region, compute plane (serverless or classic), end-of-support dates, renames, source URL, item date and date checked.
6. Run `python3 scripts/service_register.py check <register.csv> --contract-end <date> --production` and resolve every flag, or record the decision.

## 2. Status vocabulary (Databricks's own definitions)

From https://docs.databricks.com/aws/en/release-notes/release-types.md and https://docs.databricks.com/aws/en/release-notes/runtime/databricks-runtime-ver.md (read 9 December 2026):

| Status | Who can use it | For production | Interface stable | SLA | Support |
|---|---|---|---|---|---|
| Private Preview | invite only | no | no | no | engineering team |
| Beta | most customers; on by default for Premium, off by default for Enterprise; admins can enable or disable | no | no | no | engineering team |
| Public Preview | everyone (a preview can be opted out by admins) | yes | yes | yes | support team |
| GA | everyone | yes | yes | yes | support team |
| Experimental (Databricks Runtime features) | everyone | no | no | no | engineering team |

Retirement phases for platform features: **Legacy** (still available, a newer way exists, implies a future retirement), **Deprecated** (no further updates, retire soon), **End of Support** (no support; documentation archived), **End of Life** (removed). Databricks Runtime: Beta, GA (feature development, about six months), LTS (fixes backported until end of support, three years after GA), End of Support, End of Life (best effort six months after end of support).

Releases are staged: "Your Databricks account might not be updated until a week or more after the initial release date" (release-note banner).

## 3. Renames: check every time

The authoritative table is Databricks's "Renamed and deprecated Databricks product names" (https://docs.databricks.com/aws/en/resources/product-name-changes.md); a snapshot of 38 current names and 51 former names is in `product-names.json` (fetched 9 December 2026). Dated release-note evidence for the 2026 renames:

| Former name | Current name | Release note date |
|---|---|---|
| Databricks Assistant | **Genie Code** | 11 Mar 2026 |
| Databricks Asset Bundles | **Declarative Automation Bundles** | 16 Mar 2026 |
| Agent Bricks: Multi-Agent Supervisor | **Supervisor Agent** | 5 Feb 2026 |
| Databricks One, then "Genie" | **Genie One** | 27 Apr 2026 (to Genie), 9 Jun 2026 (to Genie One) |
| Vector Search (Mosaic AI Vector Search) | **Databricks AI Search** | 1 Jun 2026 |
| Delta Sharing | **OpenSharing** | 10 Jun 2026 |
| Genie Spaces | **Genie Agents** | 8 Jul 2026 |
| Simba Spark ODBC Driver | **Databricks ODBC Driver** | 25 Feb 2026 |
| Lakeflow Declarative Pipelines (earlier: Delta Live Tables, DLT) | **Lakeflow Spark Declarative Pipelines** (12 Nov 2025 note); the docs table of 9 Dec 2026 lists the current name as **Lakeflow pipeline** | 12 Nov 2025 |
| Bring Your Own Lineage | **External lineage** | 8 Jun 2026 |
| pipelines on Databricks SQL | **Standalone pipelines** | 7 May 2026 |
| Data Intelligence Platform | **Data + AI Platform** | docs table |
| Lakehouse Monitoring | **Data profiling** | docs table |
| AI Gateway, Unity AI Gateway, Mosaic AI Gateway | **Unity Gateway** (GA 4 Aug 2026) | docs table |
| Lakehouse sync | **Lakebase Change Data Feed** | docs table |

Other recent wording changes: "SQL" in the workspace sidebar became "Lakehouse" (21 May 2026); "user-defined operators" in Lakeflow Designer are "custom operators" (27 Oct 2026); "Genie Migrate" was the "agentic code converter" (GA for SQL conversion 15 Oct 2026).

**Sources lag each other.** On 9 December 2026 the Databricks product marketing page (https://www.databricks.com/product) still said "Delta Sharing" six months after the OpenSharing rename. The documentation and release notes win; say which source you followed. Some partner and cloud-provider pages also keep old names.

## 4. Lifecycle and legacy: examples to re-check (verified in release notes, 9 December 2026)

- **Knowledge Assistant and Supervisor Agent** (Agent Bricks) became **legacy** on 12 Oct 2026. Databricks recommends the Agent Bricks CLI for new agents written in code and Genie Agents for no-code.
- **Legacy features and new accounts:** accounts created after 18 Dec 2025 do not get DBFS root and mounts, Hive metastore or no-isolation shared compute; they use Unity Catalog only (release note 19 Dec 2025). Existing accounts can disable these with the "Disable legacy features" setting.
- **Hosted foundation models retire on a published schedule**, for example Claude Sonnet 4.5 on 15 Mar 2027, Gemini 3.7 Flash on 14 Jan 2027, GPT-5 and GPT-5 mini on 11 Dec 2026 (release notes of 17 to 23 Nov 2026); several others retired in July to November 2026. A design that names a model must name its retirement date or a policy for replacement.
- **Databricks Runtime:** the release-notes index (9 Dec 2026) lists 19, 18 LTS, 17.3 LTS, 16.4 LTS and 15.4 LTS as the latest. Check the support table before naming a version; a workload on an unsupported runtime gets no fixes.
- **Beta or Public Preview on 9 Dec 2026 (examples):** Lakewatch (Beta since 9 Nov 2026), attributed cost system table (Beta, 8 Dec 2026), Lakeflow Connect TeamDesk connector (Beta, 8 Dec 2026), Unity Gateway service policies and agent services (Beta), account-level URLs (Public Preview, 9 Dec 2026), Lakebase Postgres migration (Beta, 24 Nov 2026). Newly GA: Lakeflow Designer (16 Jun 2026), Unity Gateway (4 Aug 2026), Genie Ontology and Genie Search (9 Nov 2026), attribute-based access control (28 Apr 2026).

## 5. Sources, in order of trust

| Source | Use it for | URL |
|---|---|---|
| Release notes and feed | Dated launches, previews, GA, renames, retirements | https://docs.databricks.com/aws/en/release-notes/index.md · https://docs.databricks.com/aws/en/feed.xml |
| Renamed product names | Current and former names | https://docs.databricks.com/aws/en/resources/product-name-changes.md |
| Release types and support lifecycles | Definitions of preview and retirement phases; Runtime LTS | https://docs.databricks.com/aws/en/release-notes/release-types.md · https://docs.databricks.com/aws/en/release-notes/runtime/databricks-runtime-ver.md |
| What's coming | Announced changes not yet released | https://docs.databricks.com/aws/en/release-notes/whats-coming.md |
| Supported regions | Regions per cloud | https://docs.databricks.com/aws/en/resources/supported-regions.md · https://docs.databricks.com/gcp/en/resources/supported-regions.md · https://learn.microsoft.com/en-us/azure/databricks/resources/supported-regions |
| Features with limited regional availability | Per-region availability of security, compliance, serverless, ingestion and AI features | https://docs.databricks.com/aws/en/resources/feature-region-support.md |
| Designated Services and Geos | Where customer content is processed | https://docs.databricks.com/aws/en/resources/designated-services.md · https://docs.databricks.com/aws/en/resources/databricks-geos.md |
| Well-architected framework and reference architectures | Current guidance | https://docs.databricks.com/aws/en/lakehouse-architecture/ |
| Product documentation per cloud | Features differ by cloud | `/aws/en/`, `/gcp/en/` on docs.databricks.com; Azure Databricks on learn.microsoft.com |

Blogs, partner posts and community answers are leads, not evidence. Confirm in documentation or release notes.

## 6. How to word status in documents

- GA, confirmed: "Unity Gateway (generally available)". Keep the source in the register, not in the bid text.
- Beta or Private Preview: name it, say it is in beta, give the fallback. Do not put it on a production critical path without a recorded decision.
- Public Preview: name it as Public Preview and say what GA is expected to bring if Databricks has said so.
- Legacy: do not put it in a new design; if the customer uses it, show the migration path.
- Unknown: do not write "generally available". Write the plain capability and add it to the open items.
- Never write a blanket "all features are generally available" unless every register row is GA with a source dated within 30 days.
- Do not state that a feature is available in a region because it is available "on AWS". Quote the regional availability table for the cloud.
