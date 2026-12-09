---
name: databricks-architecture
description: Design, draw, review and gap-check Databricks (Data + AI Platform) architectures on AWS, Azure or GCP to current guidance. Starts with today's date and a dated check of every product used (GA, Public Preview, Beta, legacy, renamed, available in the target cloud and region) against Databricks's release notes and rename table (Genie Code, OpenSharing, AI Search, Genie Agents and others were renamed in 2026). Builds draw.io, PNG and PDF diagrams from a spec: Databricks products as plain tiles (no official icon set exists; brand terms require permission), official AWS or Azure icons for cloud services. Covers topology, networking, Unity Catalog, data flow, identity, security, AI security, governance and resilience against the Databricks well-architected framework. Use for any Databricks architecture or diagram, lakehouse or Unity Catalog design, agents or Genie design, review or gap analysis, bid architecture, or whether a Databricks feature is GA, preview, renamed or legacy.
---

# Databricks Architecture

Build architectures that a reviewer can trust on three counts: **complete** (nothing a reviewer expects is missing), **correct** (every product, feature and claim is true *today*, on the chosen cloud and in the chosen region), and **deep enough** (sized, configured and justified, not just named). Then draw them so a busy reviewer understands each page in under a minute.

Databricks renames and releases constantly. In 2026 alone: Databricks Assistant became Genie Code (11 Mar), Databricks Asset Bundles became Declarative Automation Bundles (16 Mar), Vector Search became AI Search (1 Jun), Delta Sharing became OpenSharing (10 Jun), Genie Spaces became Genie Agents (8 Jul), and Knowledge Assistant and Supervisor Agent turned legacy (12 Oct). The marketing site still used old names after the documentation changed. That is why this skill starts with the date and a dated evidence trail and never relies on memory for names or status.

What this skill carries (research of 9 Dec 2026, see `references/research-log.md`): Databricks's rename table (38 current, 51 former names); an 82-entry product catalogue with aliases, former names and dated notes; a digest of release notes from Oct 2025 to Dec 2026; status and retirement definitions; AWS and GCP region lists and regional-availability caveats; the seven-pillar well-architected framework and ten-phase deployment guide; reference-architecture swim lanes; two sample diagrams.

**Icons: Databricks publishes no diagram icon set, and its brand terms require an approved permission request for any use of its logos or artwork.** So Databricks products are plain labelled tiles, and cloud services use the official AWS and Azure icons from the sibling skills. Read `references/icons.md` before drawing.

## Workflow

Follow these steps in order. Steps 1 and 2 make the rest trustworthy; do not skip them even for a "quick diagram". Scripts are Python 3 with no extra packages; run them from the skill folder.

### Step 1. Establish today

Run `python3 scripts/asof.py`. Use the date it prints as the **as-of date** on every register, review and diagram footer. Never take the date from memory or from a document.

### Step 2. Check the currency of every product (the service register)

1. Refresh Databricks's rename table: `python3 scripts/dbx_names.py refresh`.
2. Seed the register: `python3 scripts/service_register.py init --out <work>/service-register.csv --from <diagram.drawio> <answer.docx|.md> ... --cloud AWS --regions "eu-west-2"`. It detects products (using `scripts/catalogue.json`: current names, aliases, former names) and flags former names.
3. Look up each row: `python3 scripts/dbx_lookup.py "<product or feature>"` (add `--since 2026-01-01`, `--cloud gcp`, or `--url <docs page>`). It reads the Databricks release-notes feed and the rename table and prints the sentences about GA, Public Preview, Beta, legacy, renames and regions. Then open the documentation page and the **Features with limited regional availability** page for the cloud. See `references/currency-check.md`.
4. Record status (GA / Public Preview / Beta / Private Preview / Experimental / Legacy / Deprecated / End of Support / End of Life / Unknown) for the exact **feature** ("Unity Gateway service policies", not "Unity Gateway"), cloud, region, compute plane (serverless or classic), end-of-support date, rename, source URL and date checked.
5. Run `python3 scripts/service_register.py check <register.csv> --contract-end <date> --production`: unknowns, stale checks (older than 30 days), Beta or Private Preview on the critical path, legacy and deprecated products, unconfirmed regions.

Rules that come from this, and why:
- **Only claim "generally available" for a feature with a dated GA source.** One Beta feature makes a blanket claim false.
- **Beta and Private Preview are not for production** (no SLA, unstable interface). Public Preview is supported and stable by Databricks's definition: label it Public Preview.
- **Use current names** and say which one the audience uses when Databricks's own pages differ. Check with `python3 scripts/dbx_names.py check <files>`.
- **Legacy means a replacement exists** (Knowledge Assistant and Supervisor Agent are legacy since 12 Oct 2026); do not put legacy products in a new design.
- **Do not generalise availability** across clouds or regions ("on AWS" is not "in eu-west-2").
- When you cannot confirm a status, write "Unknown – to verify" and say so.

`references/service-catalogue.md` maps Databricks products by domain as a completeness prompt, not evidence of status.

### Step 3. Icons

Run `python3 scripts/icon_packs.py check`: it shows which cloud icon packs (AWS, Azure) are installed next to this skill, with release and source. Install missing packs through the sibling skill's `fetch_icons.py` (ask the person first: it is a file download).

- Databricks products: plain tiles (`"product": "Unity Catalog"` in a spec). Do not download, recolour or bundle Databricks logos or artwork; do not use the unofficial community icon library. If the organisation holds Databricks's written permission, use `assets/icons/user/` (git-ignored). Details and the brand terms are in `references/icons.md`.
- Cloud services: `"icon": "aws:Amazon S3"` or `"icon": "azure:Azure Data Lake Storage"`. An unknown name stops the build with suggestions.
- The page footer states the product-name date and the cloud icon release.

### Step 4. Design the views

Use `references/views-catalogue.md`: context, business-technology, solution / data flow (Databricks's swim lanes), account-workspace-Unity Catalog topology, networking (three connection paths), identity, data lifecycle, security, AI, governance, resilience, operations and cost. A bid usually needs L2, topology, networking, security, AI (when used) and resilience at minimum; state which views were left out. `references/patterns.md` gives starting patterns (lakehouse, platform topology, multi-workspace Unity Catalog, serving with Lakebase and Apps, agents and Genie, sharing, federation, migration, DR). `references/ai-security.md` covers AI (OWASP LLM Top 10 2026 and Agentic Top 10 2026 names, Unity Gateway, agent legacy status, model retirement).

### Step 5. Draw for readability

Read `references/diagram-standards.md` first. Build pages from a JSON spec:

1. Start from `assets/samples/sample-1-platform-topology.json` (topology) or `sample-2-lakehouse-flow.json` (swim lanes); `python3 scripts/build_diagram.py --example` prints a minimal one.
2. `python3 scripts/build_diagram.py spec.json --out <work>/name --export png,pdf` writes the editable `.drawio`, PNG and PDF (draw.io desktop command line) and runs the linter. `LAYOUT:` lines flag former product names, tiles outside their group, arrows through tiles, labels over two lines.
3. **Look at the PNG** and fix overlaps by changing coordinates, `via` points, `label_w` or `badge_t`; rebuild. Edges are explicit poly-lines: the picture is exactly the spec.

Rules in short: one question per page and a title that states the answer; left to right with Databricks's lanes (Source, Ingest, Transform, Query/Process, Serve, Analysis, Storage); trust boundaries as groups (Databricks-managed versus your cloud account); at most about 25 to 30 tiles; 12 pt text; numbered callouts with a "Data flow" key; maturity (Beta, legacy) on the tile's second line; footer with title, version, as-of date, product-name date, cloud and icon release.

### Step 6. Review for gaps

1. `python3 scripts/drawio_lint.py <file.drawio> --min-font 12`: tile count, unlabelled arrows, tiny text, missing title, key or footer, draw.io built-in cloud shapes, Databricks artwork.
2. `python3 scripts/consistency_check.py --diagrams <*.drawio> --text <answers.docx|.md> --register service-register.csv`: products named in the words but not drawn, drawn but not explained, former names, "generally available" claims against the register.
3. `python3 scripts/dbx_names.py check <files>`: any former Databricks name in the work.
4. Work through `references/review-checklists.md`: the seven well-architected pillars, the ten production-planning phases, correctness (currency, cloud and region, compute plane, Unity Catalog, identity, residency, numbers) and depth.
5. Write a gap register (`assets/gap-register-template.csv`). High means a reviewer could mark the work down or the design could fail.

### Step 7. Hand over

Deliver in one folder: `.drawio` sources and their specs, PNG and PDF exports, the service register (CSV and a Markdown table from `service_register.py md`), the gap register, and a short change note (what changed, as-of date, what is unverified). Say plainly what you could not verify. Ask before sending, submitting, uploading or publishing anything.

## Scripts

| Script | Purpose |
|---|---|
| `scripts/asof.py` | Today's date and time for the as-of stamp |
| `scripts/dbx_names.py` | `refresh`, `status`, `list`, `check`: Databricks's rename table |
| `scripts/dbx_lookup.py` | Search the Databricks release-notes feed or a docs page; status wording; rename table |
| `scripts/service_register.py` | `init`, `check`, `md`: the dated service register |
| `scripts/icon_packs.py` | `check`, `find`: cloud icon packs from the sibling skills |
| `scripts/build_diagram.py` | JSON spec to `.drawio`, PNG, PDF, SVG |
| `scripts/drawio_lint.py` | Readability and icon checks on `.drawio` files |
| `scripts/consistency_check.py` | Words versus diagrams versus register |
| `scripts/build_catalogue.py`, `catalogue.json` | Product names, aliases, former names, notes (edit the table, rebuild) |
| `scripts/check_links.py` | Checks every URL in the skill's Markdown files |
| `scripts/package_skill.py` | Builds `databricks-architecture.skill` |
| `assets/page-frame-template.drawio`, `page-frame-spec.json` | Blank page with title, group, key and footer |
| `assets/samples/` | Two worked examples: spec, `.drawio`, PNG, PDF |
| `assets/service-register-template.csv`, `gap-register-template.csv` | Register formats with one example row each |

The `.drawio` export needs the draw.io desktop app (`drawio` on the PATH). Without it the `.drawio` is still written.

## Reference files (read when needed)

| File | Read it when |
|---|---|
| `references/currency-check.md` | Checking status, renames, legacy, regions; wording status |
| `references/product-names.json` | Databricks's rename table (fetched 9 Dec 2026) |
| `references/whats-new-digest.md` | Dated launches, previews, renames, Oct 2025 to Dec 2026, with links |
| `references/regions.md` | Region lists, Geos, Designated Services, regional gaps |
| `references/service-catalogue.md` | Making sure no relevant product was forgotten |
| `references/views-catalogue.md` | Deciding which views to draw and what each must contain |
| `references/patterns.md` | Starting from a common pattern |
| `references/diagram-standards.md` | Drawing or restyling any page |
| `references/review-checklists.md` | Reviewing completeness, correctness and depth |
| `references/ai-security.md` | Any design with generative AI, agents or machine learning |
| `references/icons.md` | Icons, brand terms, what is and is not allowed |
| `references/research-log.md` | What was checked, what could not be verified |
