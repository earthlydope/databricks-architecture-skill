# Databricks Architecture skill

A Claude skill for designing, drawing, reviewing and gap-checking Databricks (Data + AI Platform) architectures on AWS, Azure or GCP to current Databricks guidance. It is the Databricks counterpart of the AWS Architecture and Azure Architecture skills and follows the same layout and workflow.

| | |
|---|---|
| **Research date** | **9 December 2026** (see `references/research-log.md`) |
| **Databricks icons** | **None bundled, none exist to bundle.** Databricks publishes no diagram icon set, and its brand terms require an approved Permission Request for any use of its logos or artwork (https://brandguides.brandfolder.com/databricks-extended-brand-guidelines/terms-and-conditions). Databricks products are drawn as plain labelled tiles. See `references/icons.md` |
| **Cloud icons** | Read from the sibling skills: AWS Architecture Icons (release 31 July 2026 installed in `AWS Architecture`) and Azure icons (V25 in `Azure Architecture`) |
| **Product names as of** | 9 December 2026: Databricks's rename table (38 current names, 51 former names) in `references/product-names.json` |
| **Release notes read** | October 2025 to 9 December 2026 (1,012 items), plus the documentation feed (1,781 items since 15 January 2025) |
| Status | Built and tested end to end on 9 December 2026: rename table and lookup, catalogue, register, consistency and lint checks, icon-pack discovery, two sample diagrams exported to draw.io, PNG and PDF |

## What it does

1. **Starts with today's date.** Every register, review and diagram footer carries an as-of date and the product-name date.
2. **Builds a dated service register** per product, feature, cloud and region, with Databricks's own status vocabulary (GA, Public Preview, Beta, Private Preview, Experimental, Legacy, Deprecated, End of Support, End of Life). It refuses a blanket "all features are generally available" claim.
3. **Catches renamed products.** Databricks renamed many products in 2026 (Databricks Assistant to Genie Code, Delta Sharing to OpenSharing, Vector Search to AI Search, Genie Spaces to Genie Agents, Databricks Asset Bundles to Declarative Automation Bundles, and more). The diagram builder, the register and `dbx_names.py check` flag former names.
4. **Reads Databricks's release notes live** (`dbx_lookup.py`) for GA, preview, beta, legacy and retirement wording.
5. **Builds diagrams from a JSON spec**: editable `.drawio`, PNG and PDF, with Databricks's own swim lanes (Source, Ingest, Transform, Serve, Analysis, Storage), trust-boundary groups (Databricks-managed versus your cloud account), numbered callouts and a data-flow key.
6. **Covers 12 views**, from topology and networking to Unity Catalog, identity, security, AI security, resilience and cost, with patterns for common Databricks architectures.
7. **Checks gaps** against the seven-pillar Databricks well-architected framework and the ten-phase production-planning guide.

## Install

Clone or copy this folder to `~/.claude/skills/databricks-architecture/` (the folder name must match the skill name), or unzip `databricks-architecture.skill` there. For cloud icons, keep the AWS Architecture and Azure Architecture skills (with their icons installed) next to it or in `~/.claude/skills`; `python3 scripts/icon_packs.py check` shows what is found.

Requirements: Python 3 (no extra packages) and, for PNG and PDF export, the draw.io desktop app with the `drawio` command line (`brew install --cask drawio`).

## Quick start

```bash
python3 scripts/asof.py
python3 scripts/dbx_names.py refresh
python3 scripts/dbx_lookup.py "AI Search" --since 2026-05-01
python3 scripts/icon_packs.py check
python3 scripts/build_diagram.py assets/samples/sample-2-lakehouse-flow.json --out out/lakehouse --export png,pdf
```

## Folder layout

| Path | Contents |
|---|---|
| `SKILL.md` | The workflow Claude follows (7 steps) |
| `references/` | Currency check, rename table, release-notes digest, regions and Geos, product catalogue, views, patterns, diagram standards, review checklists, AI security, icons and brand terms, research log |
| `scripts/` | Python tools (table in `SKILL.md`) and `catalogue.json` |
| `assets/samples/` | Two worked examples: spec, `.drawio`, PNG, PDF |
| `assets/icons/user/` | Empty on purpose: your own icons, only if you hold Databricks's permission (git-ignored) |
| `assets/page-frame-template.drawio`, `page-frame-spec.json` | Blank page frame |
| `assets/*-register-template.csv` | Service register and gap register formats |
| `databricks-architecture.skill` | Installable package (zip), built by `scripts/package_skill.py`; not in git |

## Refreshing

| When | Do |
|---|---|
| Before every piece of work | `scripts/asof.py`, `scripts/dbx_names.py refresh` |
| New renames or products | Edit the table in `scripts/build_catalogue.py`, run it, add the dated source to `references/research-log.md` |
| Links | `python3 scripts/check_links.py` |
| Package | `python3 scripts/package_skill.py` |

## Brand and licence: read before sharing

Databricks Materials (brands, products, logos, web pages, screenshots and other distinctive features) may be used only with Databricks's approval of a Permission Request, only as provided, and unmodified. This skill therefore bundles and downloads no Databricks artwork and does not use the unofficial community icon library. The tile palette is the skill's own, not Databricks's brand palette. The sample diagrams use the AWS icons under AWS's permission to create architecture diagrams (embedded in the `.drawio` files); keep that in mind if you share the samples. For questions write to legal@databricks.com (Databricks) or trademarks@amazon.com (AWS).

## What could not be verified

Listed in full in `references/research-log.md`, section 3. Main items: an official Databricks icon set (none found); Azure Databricks region and feature details; GCP details beyond regions; prices, quotas and SLAs; compliance standards per region. The skill marks these Unknown rather than guessing.

## Boundaries

The skill is generic. It contains no client names or proposal details. Sample diagrams are fictional.
