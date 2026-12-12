---
name: magpie-models
description: List the current Magpie model IDs and reasoning levels when choosing a model or checking whether a requested model is available.
disable-model-invocation: true
---

# Magpie Models

Run the [catalog script](scripts/list_models.py) with Python 3. Resolve its path from this skill directory. It uses only the standard library.

```sh
python scripts/list_models.py
```

The script reads the service URL from `magpie status --json` and queries `/v1/models`. Report the exact IDs, including provider prefixes, and the reasoning levels relevant to the request. A value of `none` means Magpie listed no levels for that model.

If the query fails, report the error. If dispatch matters, check that the selected tool accepts the exact model and level as well. A catalog entry alone cannot confirm that a worker can use it.
