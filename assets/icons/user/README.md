# Your own icons (optional)

This folder is empty on purpose. Databricks publishes no diagram icon set and its brand terms require an approved permission request for any use of its
logos or artwork (see `../../../references/icons.md`). If your organisation holds that permission, put the files here exactly as provided and list them in
`map.json`:

```json
{"Unity Catalog": "uc.svg", "Lakeflow Jobs": "jobs.svg"}
```

then use `"icon": "user:Unity Catalog"` in a diagram spec. Files and `map.json` in this folder are ignored by git, so artwork is never published by accident.
