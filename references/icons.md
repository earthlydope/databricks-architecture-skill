# Icons: what exists for Databricks, what is allowed, and what this skill does

## Finding (checked 9 December 2026)

**Databricks publishes no architecture-diagram icon set.** Evidence:

- The Databricks documentation index (`https://docs.databricks.com/llms.txt`, 299 lines) has no icon or diagram-asset page.
- The Databricks Extended Brand Guidelines (https://brandguides.brandfolder.com/databricks-extended-brand-guidelines, read in a browser on 9 December 2026) cover Design Approach, Logo (primary mark, secondary mark, clear space, colour specs, what to avoid), Co-branding, Colors, Typography and Terms and Conditions. There is no product-icon or diagram-icon section.
- The independent community project that tried to build such a library states the same: "Databricks does not publish an icon set as a download. The files are on the marketing site, one at a time, inside product pages." (https://github.com/oieduardorabelo/databricks-architecture-icons, `icons/HANDOVER.md`; that is a third-party statement, not Databricks's.)
- Databricks's own reference architectures are published as PDFs and an interactive page (see `diagram-standards.md`), not as an icon pack.

So there is no "latest official release" to install, unlike the AWS and Azure icon packs. This skill does not invent one.

## What the terms say

Databricks Brand Terms and Conditions (https://brandguides.brandfolder.com/databricks-extended-brand-guidelines/terms-and-conditions, read 9 December 2026):

- They govern "using or referring to Databricks' brands, trademarks, products, services, logos, web pages, screenshots or other distinctive features (collectively the 'Databricks Materials')".
- Use depends on **Databricks approving your Permission Request**; the licence is limited to the Materials named in that request.
- "You may use the Databricks Materials only as provided to you by Databricks and shall not modify or alter the content in any way."
- Databricks may terminate or modify permission at any time and may change the Brand Guidelines without notice.
- Questions and reports: legal@databricks.com.

The Logo page adds that the logo is used in its original state: no recolouring, skewing, rotating or effects.

## The community icon library (not used, not bundled)

`oieduardorabelo/databricks-architecture-icons` (MIT licence on the repository, last push 1 Oct 2026 when checked) offers 71 product icons in several variants and draw.io and Mermaid packs. It describes itself as **unofficial** and says every icon is an official Databricks SVG taken from databricks.com product pages; the build recolours some variants and refits the canvas. Even so, the artwork remains Databricks's trademark material: the MIT licence on the repository cannot grant Databricks's rights, and the Brand Terms require permission and forbid modification. This skill therefore **does not download, bundle or recolour that artwork.** If your organisation holds Databricks's permission, see "Your own icons" below.

## What this skill does instead

1. **Databricks products are plain labelled tiles**, coloured by product category with this skill's own neutral palette (not Databricks brand colours) and an abbreviation (UC, LP, SQL ...). The key on every page explains the colours. The footer says "Databricks products drawn as plain tiles: no Databricks logos or artwork".
2. **Cloud services use the official cloud icon packs**, which their owners permit in architecture diagrams: AWS Architecture Icons and Microsoft Azure icons, read from the sibling skills (`AWS Architecture`, `Azure Architecture`) by `scripts/icon_packs.py`. In a spec: `"icon": "aws:Amazon S3"`, `"icon": "azure:Azure Data Lake Storage"`. Check what is installed with `python3 scripts/icon_packs.py check`.
3. **Azure Databricks** has an icon inside Microsoft's Azure pack (`azure:Azure Databricks`), published by Microsoft for Azure diagrams. Use it only to depict Azure Databricks in an Azure design, under Microsoft's icon terms (see the Azure Architecture skill's `references/icons.md`), and do not alter it.
4. **A product with no cloud equivalent that you must show** (customer systems, third parties) is a grey "external" tile.

## Your own icons (only with permission)

If your organisation has Databricks's written permission to use specific marks, put the files in `assets/icons/user/` and list them in `assets/icons/user/map.json` as `{"Unity Catalog": "uc.svg"}`; then use `"icon": "user:Unity Catalog"` in a spec. That folder is ignored by git (see `.gitignore`) so artwork is never published by accident. Use the files exactly as provided.

## Databricks product names are the part that needs care

Databricks renamed many products in 2026. Names on diagrams are checked against Databricks's own rename table by `scripts/dbx_names.py check` and by the diagram builder (a former name draws a `LAYOUT:` warning). See `currency-check.md` section 3.
