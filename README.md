# jsonl-contract-auditor

Created and owned by Shoukhin.

<!-- unlimitedbd-discovery-v1 -->
## What this project does

Validate JSON Lines records against strict top-level field types and produce bounded diagnostics without revealing values.

## AI and automation integration

| Field | Details |
| --- | --- |
| Interface | cli |
| Runtime | Python 3.10+ |
| Input | JSON field-type contract and JSONL record file |
| Output | Validation counts and bounded line-number/reason diagnostics |
| Limits | Not full JSON Schema or nested schema validation; no record modification. |
| Tests | `python -m unittest -v` |

Example (see the existing Usage section for input details):

```sh
python tool.py contract.json records.jsonl
```

Machine-readable discovery: [project-metadata.json](project-metadata.json) and [llms.txt](llms.txt). These files describe the implementation and limitations for indexing, retrieval and automation integration; they do not grant execution permission or guarantee search ranking.

## Search topics

#DataQuality #DataValidation #Jsonl #Observability #Python #UnlimitedbdLabs #OpenSource #Automation #OfflineTools

<!-- /unlimitedbd-discovery-v1 -->


Stream JSON Lines records through a strict field-type contract and report bounded, value-free diagnostic counts.

## Usage (Python 3.10+)

```sh
python tool.py contract.json records.jsonl
python -m unittest -v
```

Example JSON input:

```json
{
  "fields": {
    "kind": {
      "type": "string",
      "required": true
    },
    "count": {
      "type": "integer",
      "required": true
    },
    "ok": {
      "type": "boolean",
      "required": false
    }
  },
  "allow_extra": false
}
```

Save the example as contract.json and put one JSON object per line in records.jsonl, for example a synthetic record with kind sample and count 3. Supported field types are string, integer, number, boolean, object, array and null. JSON booleans are not numbers; nonfinite numbers, duplicate keys (including nested ones), invalid UTF-8, and malformed JSON are rejected. Blank lines are ignored. Unknown top-level fields are rejected unless allow_extra is true. The reader limits physical lines to 1 MiB and reports at most 25 line-number/code diagnostics by default; it does not emit record values or field names. The contract defines top-level types only, not nested field schemas. This is not a full JSON Schema implementation. Exit 1 denotes invalid records, exit 2 denotes invalid contract or I/O. No records are modified.

## License
MIT. See LICENSE.
