# Diagram standards: easy to read, hard to misread

Reviewers read architecture pages fast, often printed, often next to the answer text. A good page lets them say what it shows in one sentence after thirty seconds. Databricks does not publish diagram-drawing guidelines of its own; these rules follow the structure of Databricks's reference architectures (below) and the readability rules used across the sibling AWS and Azure skills.

## 1. One page, one question

- The title states the answer, not the topic: "Databricks keeps control-plane services apart from the compute that reads your own storage", not "Architecture".
- A one-line subtitle gives scope: cloud, region, environment, what is in and out.
- If a page answers two questions, split it.

## 2. Use Databricks's own swim lanes for data flows

Databricks's reference architectures (https://docs.databricks.com/aws/en/lakehouse-architecture/reference.html, read 9 December 2026) are organised along the swim lanes **Source, Ingest, Transform, Query/Process, Serve, Analysis and Storage**, plus **Collaboration** (OpenSharing, Marketplace, Clean Rooms) and **Integrate** (identity providers, external AI services, orchestrators). They also show "common capabilities for all workloads": data and AI governance (Unity Catalog, data quality monitoring, system tables), the data intelligence engine, and automation and orchestration (Lakeflow Jobs, pipelines, CI/CD). Reuse these lanes: reviewers who know Databricks expect them. Sample 2 (`assets/samples/sample-2-lakehouse-flow.*`) does.

Databricks offers the reference architectures as PDFs in 11 x 17 format per use case (for example batch, Lakeflow, BI, AI, generative AI agent, apps, sharing, catalogue federation, Lakehouse Federation) and an interactive version at https://databricks-industry-solutions.github.io/databricks-reference-architecture/app/index.html?cloud=aws . They show AWS services and the Databricks platform only; the cloud services are "selected to illustrate the concepts and are not exhaustive".

## 3. Layout

- Flow left to right. Cross-cutting services (governance, identity, observability, storage) sit in labelled bands.
- Group by **trust and ownership boundary** first: Databricks-managed (control plane, serverless compute plane), customer cloud account or subscription (classic compute plane, storage), customer network, external users and systems. Group types in the builder: `databricks-account`, `control-plane`, `serverless-plane`, `classic-plane`, `workspace`, `metastore`, `cloud-account`, `network`, `storage`, `external`, `lane`, `generic`.
- Align to a grid; equal spacing; right angles; avoid crossing arrows by re-ordering tiles.
- At most about 25 to 30 tiles or icons per page. Above that, split and refer to the other page.

## 4. Tiles, icons and labels

- Databricks products are **plain tiles** coloured by category; cloud services use the official cloud icons (`icons.md`). One size for all tiles and icons on a page.
- Every tile has a label with the **current product name** on line one and its role on line two ("Lakeflow pipelines" / "bronze, silver, gold"). Two lines at most; do not break a word.
- Use current names. Former names (Delta Live Tables, Databricks Assistant, Delta Sharing, Vector Search, Genie Spaces, Databricks Asset Bundles and others) signal stale work: see `currency-check.md`.
- Mark maturity on the tile's second line when a product or feature is not GA: "Beta", "Public Preview", "legacy". A Beta feature on a production path needs a recorded decision.
- Same component, same name, tile colour and position logic on every page. Say which cloud (AWS, Azure, GCP) the page is drawn for; cloud-specific features differ.

## 5. Lines

- At most three line styles, explained in the key: solid (request or data flow), dashed (asynchronous or event), dotted (control, identity, telemetry or governance). Arrowheads show direction.
- Number the main steps with callouts (black circle, white numeral, one size) and explain them in a "Data flow" key, one sentence each. Label an arrow when the protocol or purpose is not obvious.

## 6. Text, colour and accessibility

- 12 pt or larger. Plain words; spell out acronyms once per page.
- Colour is never the only signal: tiles carry an abbreviation and a label; the key lists the colours. Keep group fills pale.

## 7. Every page has

- Title, subtitle, key, numbered data-flow notes where there are flows.
- Footer: document name, page reference, version, **as-of date**, "Databricks product names as of <date> (docs.databricks.com)", the cloud, the cloud icon release used, and the statement that Databricks products are plain tiles.
- A marker for anything in a later phase.

## 8. Words and pictures must match

Every component on a page must be named in the accompanying text, and every product the text relies on must appear on at least one page: `consistency_check.py`. Reviewers score what is written.

## 9. Files

Keep the `.drawio` source and the JSON spec next to the PNG and PDF exports; never edit an export. After any change, re-export, re-run `drawio_lint.py` and `consistency_check.py`, and update the footer date. The builder draws arrows as explicit poly-lines: if you move a tile in draw.io, move its arrows, or change the spec and rebuild.
