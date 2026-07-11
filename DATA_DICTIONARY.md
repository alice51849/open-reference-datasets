# Family travel mission taxonomy: data dictionary

The canonical source is
[`datasets/family-travel-missions.json`](datasets/family-travel-missions.json). It contains
12 travel scenarios, seven observation targets per scenario and three participation modes.
The generated CSV is the Cartesian product of those dimensions: **252 records**.

## Design boundaries

- `en` and `zh-Hant` are [BCP 47](https://www.rfc-editor.org/rfc/bcp/bcp47.txt) language tags.
- Participation modes are alternatives, not age bands, developmental stages or ability levels.
- Every prompt is optional, adult-supervised and restricted to safely stationary or seated use.
- Photo tasks and driver interaction are prohibited.
- No name, age, destination, precise location, photo, itinerary or completion record is requested.
- Official sources support specific safety boundaries but do not endorse this dataset.
- Current local, venue, carrier, crew, ranger and supervising-adult instructions always take
  precedence.

## JSON structure

| Path | Type | Meaning |
| --- | --- | --- |
| `scope` | object | Expected counts for scenarios, targets, modes and flat CSV records. |
| `privacyDesign` | object | Dataset-wide collection and privacy exclusions. |
| `officialReferences[]` | array | Stable IDs and official URLs used only for relevant safety boundaries. |
| `participationModes[]` | array | Three bilingual templates containing one `{target}` placeholder. |
| `scenarios[]` | array | Twelve travel settings with bilingual names and safety controls. |
| `scenarios[].targets[]` | array | Seven bilingual observation targets for each scenario. |

All `id` values use lowercase kebab-case. Scenario IDs are globally unique; target IDs are
unique within a scenario; participation-mode IDs and official-reference IDs are globally unique.

## CSV columns

| Column | Type | Meaning |
| --- | --- | --- |
| `scenario_id` | string | Stable scenario ID. |
| `scenario_name_en` | string | English scenario name. |
| `scenario_name_zh_hant` | string | Traditional Chinese scenario name. |
| `target_id` | string | Target ID, unique within its scenario. |
| `target_en` | string | English observation target. |
| `target_zh_hant` | string | Traditional Chinese observation target. |
| `participation_mode_id` | string | Stable non-age, non-ability mode ID. |
| `participation_mode_name_en` | string | English mode name. |
| `participation_mode_name_zh_hant` | string | Traditional Chinese mode name. |
| `prompt_en` | string | Complete English prompt. |
| `prompt_zh_hant` | string | Complete Traditional Chinese prompt. |
| `stationary_required` | boolean | Always `true`. |
| `photo_task_allowed` | boolean | Always `false`. |
| `driver_interaction_allowed` | boolean | Always `false`. |
| `adult_supervision_required` | boolean | Always `true`. |
| `skip_allowed` | boolean | Always `true`. |
| `safety_boundary_en` | string | English scenario-specific safety boundary. |
| `safety_boundary_zh_hant` | string | Traditional Chinese safety boundary. |
| `official_reference_ids` | string list | Pipe-delimited relevant official-source IDs; may be empty. |

The tuple `scenario_id + target_id + participation_mode_id` is the CSVW primary key.

## Discovery metadata

`family-travel-missions.csv-metadata.json` describes the CSV with the W3C CSV on the Web
vocabulary. `family-travel-missions.dcat.jsonld` describes the complete dataset and its JSON
and CSV distributions with DCAT 3 JSON-LD. The public HTML landing page separately embeds a
`schema.org/Dataset` graph for web search discovery.

## Citation

Suggested attribution:

> Lumi Apps (2026), *Privacy-first family travel mission taxonomy*, version 1.0.0,
> CC BY 4.0, https://alice51849.github.io/ios-app-guide/data/family-travel-missions.html

The dataset is original. Reusers should retain the license, creator, version and canonical
identifier, and should not imply endorsement by the agencies named in `officialReferences`.
