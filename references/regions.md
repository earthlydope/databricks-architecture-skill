# Clouds, regions, Geos and availability caveats

Sources (read 9 December 2026): https://docs.databricks.com/aws/en/resources/supported-regions.md , https://docs.databricks.com/gcp/en/resources/supported-regions.md , https://docs.databricks.com/aws/en/resources/feature-region-support.md , https://docs.databricks.com/aws/en/resources/databricks-geos.md , https://docs.databricks.com/aws/en/resources/designated-services.md . Re-read them before relying on this file.

## Clouds

Databricks workspaces can be hosted on AWS, Microsoft Azure and Google Cloud. Documentation is per cloud: `docs.databricks.com/aws/en/...`, `docs.databricks.com/gcp/en/...`, and **Azure Databricks is documented on Microsoft Learn** (https://learn.microsoft.com/en-us/azure/databricks/). Features, regions and previews differ by cloud: the release-note feed that `dbx_lookup.py` reads is the AWS one (`--cloud gcp` reads the GCP one). For Azure, read Microsoft Learn's Azure Databricks release notes and region list; this skill has not verified Azure Databricks's current region list (see `research-log.md`).

## AWS regions (17, 9 Dec 2026)

| Region | Location |
|---|---|
| ap-northeast-1 | Asia Pacific (Tokyo) |
| ap-northeast-2 | Asia Pacific (Seoul) |
| ap-south-1 | Asia Pacific (Mumbai) |
| ap-southeast-1 | Asia Pacific (Singapore) |
| ap-southeast-2 | Asia Pacific (Sydney) |
| ap-southeast-3 | Asia Pacific (Jakarta) |
| ca-central-1 | Canada (Central) |
| eu-central-1 | EU (Frankfurt) |
| eu-west-1 | EU (Ireland) |
| eu-west-2 | EU (London) |
| eu-west-3 | EU (Paris) |
| sa-east-1 | South America (Sao Paulo) |
| us-east-1 | US East (Northern Virginia) |
| us-east-2 | US East (Ohio) |
| us-gov-west-1 | US Gov West (Pendleton) |
| us-west-1 | US West (Northern California) |
| us-west-2 | US West (Oregon) |

## Google Cloud regions (15, 9 Dec 2026)

| Region | Location |
|---|---|
| asia-northeast1 | Tokyo, Japan |
| asia-south1 | Mumbai, India |
| asia-southeast1 | Singapore |
| australia-southeast1 | Sydney, Australia |
| europe-west1 | Belgium, Europe |
| europe-west2 | England, Europe |
| europe-west3 | Frankfurt, Germany |
| me-central2 | Dammam, Saudi Arabia |
| northamerica-northeast1 | Montréal, Canada |
| southamerica-east1 | São Paulo, Brazil |
| us-central1 | Iowa, US |
| us-east1 | South Carolina, US |
| us-east4 | Virginia, US |
| us-west1 | Oregon, US |
| us-west4 | Nevada, US |

## Geos and Designated Services

A **Geo** is a group of regions Databricks uses to give predictability about where customer content is processed: Americas (United States, Brazil, Canada); Asia (Hong Kong, Indonesia, Japan, South Korea, Singapore); Australia and New Zealand; Europe (EEA, Switzerland, United Kingdom); India; Mainland China; Middle East and Africa (Qatar, South Africa, United Arab Emirates). Customer content is processed in the workspace's Geo except for certain **Designated Services** (including those that power AI workloads); if a Designated Service is not available in the workspace's Geo, an account admin may allow processing in another Geo. **Cross-Geo processing is enabled by default for workspaces in Geos outside the US and EU that do not have a compliance security profile.** On a diagram or in text about AI features, say which Geo processes the data and whether cross-Geo processing is on.

## Availability caveats that change designs

1. **Features arrive region by region.** Databricks keeps "Features with limited regional availability" per cloud (sections: security, compliance, resilience, serverless, ingestion, AI and ML, agents, AI functions, model serving, MCP). From the AWS serverless table of 9 Dec 2026:
- **Model Training - forecasting**: not offered in `ap-southeast-3`, `us-gov-west-1`, `us-west-1`
- **Databricks Apps**: not offered in `ap-southeast-3`, `us-west-1`
- **Databricks Sandbox (Beta)**: not offered in `ap-southeast-3`, `us-gov-west-1`, `us-west-1`
- **Serverless workspaces**: not offered in `us-gov-west-1`
- **Default storage**: not offered in `us-gov-west-1`
- **Lakebase**: not offered in `us-gov-west-1`, `us-west-1`
- **Lakehouse Real-Time (Beta)**: not offered in `us-gov-west-1`
   Serverless compute in `us-gov-west-1` is Public Preview for notebooks, jobs and Lakeflow pipelines (footnote on that table). Treat these as examples: always read the table for your cloud.
2. **Networking features have their own table** (customer-managed keys, AWS PrivateLink for classic compute, firewall enablement for serverless compute, inbound PrivateLink for performance-intensive services, serverless private connectivity to S3 FIPS endpoints), with availability-zone restrictions for performance-intensive services.
3. **Compliance standards** are available per region and per compute type (serverless and standard compute): confirm the standard in the region before claiming it.
4. **Labels differ between pages.** The serverless table of 9 Dec 2026 labels `us-east-1` "US East (Northern Virginia, formerly Oregon)" while the supported-regions page says "US East (Northern Virginia)". Use the region code, not the label.
5. **Preview in one cloud, GA in another** happens: record cloud and region with every status.

## Where to look

| Question | Source |
|---|---|
| Is region X supported on cloud Y? | the supported-regions page for that cloud |
| Is feature Z in region X? | Features with limited regional availability (that cloud) |
| Where is customer content processed? | Geos and Designated Services pages |
| Did Z launch in X recently? | `python3 scripts/dbx_lookup.py "Z"` (a missing item is not proof of absence) |
