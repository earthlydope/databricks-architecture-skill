# Research log: what was checked, where, and what could not be verified

Research date: **9 December 2026** (the date on the machine). Everything below was read from Databricks's own sites unless stated. The skill carries these facts as dated evidence, not as a standing truth: re-run the scripts before relying on them.

## 1. Sources read

| # | Source | What was taken | How |
|---|---|---|---|
| 1 | Databricks documentation index, https://docs.databricks.com/llms.txt (299 lines) | Structure of the docs; the rename page; confirmation that no icon or diagram-asset page is listed | HTTP fetch |
| 2 | Renamed and deprecated product names, https://docs.databricks.com/aws/en/resources/product-name-changes.md | 38 current names and 51 former names -> `references/product-names.json` | HTTP fetch, parsed (`scripts/dbx_names.py`) |
| 3 | Release notes index and monthly pages, https://docs.databricks.com/aws/en/release-notes/ (October 2025 to December 2026), 1,012 items | Launches, previews, GA, renames, legacy and retirement notices with dates | HTTP fetch, parsed |
| 4 | Documentation release-notes feed, https://docs.databricks.com/aws/en/feed.xml (1,781 items, 15 Jan 2025 to 9 Dec 2026) | Source of `scripts/dbx_lookup.py` and of `references/whats-new-digest.md` | HTTP fetch |
| 5 | Release types, https://docs.databricks.com/aws/en/release-notes/release-types.md; support lifecycles, https://docs.databricks.com/aws/en/release-notes/runtime/databricks-runtime-ver.md | Definitions of Private Preview, Beta, Public Preview, GA; Legacy, Deprecated, EoS, EoL; Runtime LTS rules | HTTP fetch |
| 6 | Well-architected framework and reference architectures, https://docs.databricks.com/aws/en/lakehouse-architecture/ (index, well-architected, reference, scope, guiding principles, deployment guide, pillar pages) | Seven pillars and principles; swim lanes; ten production-planning phases; reference-architecture PDF names | HTTP fetch |
| 7 | Networking overview, https://docs.databricks.com/aws/en/security/network/index.md | Three connection points; networking cost note | HTTP fetch |
| 8 | Supported regions (AWS and GCP), Features with limited regional availability, Geos, Designated Services | Region lists; example regional gaps; Geo definitions; cross-Geo default | HTTP fetch, parsed |
| 9 | Databricks Extended Brand Guidelines (Brandfolder): design approach, logo, colors, terms and conditions | Brand terms: permission request, use as provided, no modification; logo rules; palette (not used) | Built-in browser, page text read |
| 10 | Databricks product page, https://www.databricks.com/product | Marketing wording (still "Delta Sharing" on 9 Dec 2026) | HTTP fetch |
| 11 | Community icon project, https://github.com/oieduardorabelo/databricks-architecture-icons (README, MANIFEST, HANDOVER, licence field) | Existence, MIT licence on the repository, "unofficial", source URLs on databricks.com | GitHub API (read only) |
| 12 | OWASP Gen AI Security Project: LLM Top 10 2026, Agentic Top 10 2026 | Risk names (non-Databricks source) | HTTP fetch |
| 13 | Sibling skills in this folder (AWS Architecture, Azure Architecture) | Layout, scripts, cloud icon packs | Read only |

## 2. Verified (checked against the source named, 9 December 2026)

- That no diagram icon set appears in the documentation index or in the brand guidelines' navigation, and the brand terms quoted in `icons.md`.
- Every rename, status and date tagged "[v]" in `scripts/catalogue.json`, `currency-check.md`, `ai-security.md`, `patterns.md` and `whats-new-digest.md`: each ties to a release-note item or a documentation page named there.
- Region lists, the example regional gaps, the Geo table and the cross-Geo default.
- The seven pillars, their principles, the ten deployment phases and the reference-architecture lanes.
- The current OWASP names.
- All URLs in the references returned HTTP 200 when checked (`scripts/check_links.py`).

## 3. Could not be verified (marked Unknown or not claimed)

1. **An official Databricks icon set.** None found. A set may exist behind a permission request or inside the Brandfolder asset library (the guidelines site shows a "Download Logo" button only). Ask Databricks (legal@databricks.com or your account team) if you need product marks.
2. **Whether the community icon library's use is acceptable.** Not tested with Databricks; the skill avoids it.
3. **Azure Databricks.** Its documentation is on Microsoft Learn; the Azure region list, feature differences and release notes were not read (only that the supported-regions page exists). Treat Azure-specific statements as Unknown until checked.
4. **GCP details** beyond the region list.
5. **Features not in the AWS documentation feed.** The feed read is the AWS one; features may be GA on AWS and Preview elsewhere, or the reverse.
6. **Prices, DBU rates, quotas and SLAs.** Not researched.
7. **Compliance standards per region and compute type.** Only the existence of the table was recorded.
8. **The reference-architecture PDFs and the interactive reference architecture site.** Names and links were read from the docs page; the PDFs were not downloaded.
9. **Databricks's External Use Schedule and trademark contract terms** (customer contracts). Not read; the brand terms were.
10. **Product details older than October 2025** (the monthly pages read start there; the feed adds 2025 items, not read in depth).
11. **Foundation-model catalogue.** Only retirement notices were read.
12. **Which names the audience uses.** Databricks's own pages still show old names in places; ask.

## 4. Method notes and traps found

- The marketing site and the documentation disagree on names (OpenSharing versus Delta Sharing); documentation and release notes win. Release notes can also chain renames (Databricks One to Genie to Genie One within six weeks).
- Release notes are staged: a feature announced on a date may reach an account a week or more later.
- A feature's status differs by cloud and region; the feed read is the AWS documentation.
- The community icon repository's own description says "official Databricks artwork" yet "unofficial": both are true, which is why it is not used.
