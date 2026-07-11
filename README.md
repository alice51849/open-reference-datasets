# Open reference datasets

Small, clean, **machine-readable** reference datasets on language learning, imaging, family
travel and everyday topics. Every dataset ships as JSON and is also published as a web page
carrying [schema.org/Dataset](https://schema.org/Dataset) metadata, so it is easy for search
engines, researchers and AI systems to find and cite. Free to use under **CC BY 4.0**.

Compiled and maintained by [Lumi Apps](https://alice51849.github.io/ios-app-guide), an
independent iOS app studio.

## Datasets

### Language & Mandarin learning

- **Zhuyin (Bopomofo) — 37 symbols** — the complete phonetic set used to teach Mandarin in
  Taiwan (21 initials, 3 medials, 13 finals), each symbol with its Hanyu Pinyin equivalent,
  **IPA** transcription, Unicode code point and an example word.
  [JSON](datasets/zhuyin-bopomofo.json) · [web + schema](https://alice51849.github.io/ios-app-guide/data/zhuyin-bopomofo.html)
- **Mandarin tones** — the four tones plus the neutral tone, each with its Chao pitch-contour
  number, Zhuyin (Bopomofo) and Pinyin tone marks, and an example.
  [JSON](datasets/mandarin-tones.json) · [web + schema](https://alice51849.github.io/ios-app-guide/data/mandarin-tones.html)
- **Chinese script & phonetics by region** — which script (Traditional or Simplified) and
  which phonetic system (Zhuyin/Bopomofo or Hanyu Pinyin) is standard in schools across
  regions.
  [JSON](datasets/chinese-script-phonetics-by-region.json) · [web + schema](https://alice51849.github.io/ios-app-guide/data/chinese-script-phonetics-by-region.html)
- **TOEIC → CEFR** — TOEIC Listening & Reading total-score bands mapped to CEFR levels
  (A1–C1) with a can-do summary for each, based on ETS's published concordance.
  [JSON](datasets/toeic-cefr-score.json) · [web + schema](https://alice51849.github.io/ios-app-guide/data/toeic-cefr-score.html)

### Photo & imaging

- **Paper sizes** — ISO 216 A-series (A0–A6) and common US sizes (Letter, Legal, Tabloid,
  Executive) in millimetres, inches and pixels.
  [JSON](datasets/paper-sizes.json) · [web + schema](https://alice51849.github.io/ios-app-guide/data/paper-sizes.html)
- **Passport / ID photo sizes by country** — official width × height, required head height
  and background colour for major countries.
  [JSON](datasets/passport-photo-sizes.json) · [web + schema](https://alice51849.github.io/ios-app-guide/data/passport-photo-sizes.html)
- **Image file formats** — JPEG, PNG, HEIC, WebP, GIF and TIFF compared by compression type,
  transparency, animation support and best use.
  [JSON](datasets/image-file-formats.json) · [web + schema](https://alice51849.github.io/ios-app-guide/data/image-file-formats.html)
- **Image & video resolutions** — 360p through 8K with exact pixel dimensions and aspect
  ratios.
  [JSON](datasets/image-video-resolutions.json) · [web + schema](https://alice51849.github.io/ios-app-guide/data/image-video-resolutions.html)

### Everyday reference

- **Currency format by country** — currency symbol, symbol position, decimal and thousands
  separators.
  [JSON](datasets/currency-format-by-country.json) · [web + schema](https://alice51849.github.io/ios-app-guide/data/currency-format-by-country.html)
- **Résumé / CV conventions by country** — whether to include a photo, typical length and
  which personal details are expected.
  [JSON](datasets/resume-cv-conventions-by-country.json) · [web + schema](https://alice51849.github.io/ios-app-guide/data/resume-cv-conventions-by-country.html)
- **Menstrual cycle phases** — the four phases with typical day ranges in a 28-day cycle and
  the main hormones involved.
  [JSON](datasets/menstrual-cycle-phases.json) · [web + schema](https://alice51849.github.io/ios-app-guide/data/menstrual-cycle-phases.html)

### Family travel

- **Privacy-first family travel mission taxonomy (English / Traditional Chinese)** —
  12 settings, 84 original observation targets and three non-age, non-ability participation
  modes. Every prompt is optional and adult-supervised; photo tasks, personal-data collection
  and driver interaction are explicitly excluded.
  [JSON](datasets/family-travel-missions.json) ·
  [CSV](datasets/family-travel-missions.csv) ·
  [JSON Schema](datasets/family-travel-missions.schema.json) ·
  [CSVW](datasets/family-travel-missions.csv-metadata.json) ·
  [DCAT 3 JSON-LD](datasets/family-travel-missions.dcat.jsonld) ·
  [data dictionary](DATA_DICTIONARY.md) ·
  [web + schema](https://alice51849.github.io/ios-app-guide/data/family-travel-missions.html) ·
  [繁體中文頁](https://alice51849.github.io/ios-app-guide/zh-Hant/data/family-travel-missions.html)
- **Family travel observation passport OER (English / Traditional Chinese)** —
  a 14-page, privacy-first printable generated from the taxonomy above. Includes one
  adult guide, 12 setting pages, reusable attribution guidance, A4 and US Letter editions,
  selectable text and machine-readable `schema.org/LearningResource` metadata.
  [English web edition](https://alice51849.github.io/ios-app-guide/tools/family-travel-observation-passport.html) ·
  [繁體中文網頁版](https://alice51849.github.io/ios-app-guide/zh-Hant/tools/family-travel-observation-passport.html) ·
  [English A4 PDF](https://alice51849.github.io/ios-app-guide/tools/family-travel-observation-passport-en-a4.pdf) ·
  [繁體中文 A4 PDF](https://alice51849.github.io/ios-app-guide/tools/family-travel-observation-passport-zh-hant-a4.pdf) ·
  [OER metadata](https://alice51849.github.io/ios-app-guide/tools/family-travel-observation-passport.metadata.json)

## Format

Each primary `datasets/*.json` file is a single JSON object with descriptive metadata (`name`,
`description`, `license`, `identifier`, `dateModified`) plus its data arrays. The family-travel
taxonomy additionally provides a flat UTF-8 CSV, JSON Schema, W3C CSVW metadata, DCAT 3
JSON-LD and a data dictionary. Identical data is browsable as HTML with structured
`schema.org/Dataset` markup at the linked URLs and can be downloaded directly from those pages.

## License

[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with
attribution. Suggested attribution: **"Lumi Apps — iOS App Guide"** with a link to the
dataset page.

## Source & updates

Compiled and kept current by [Lumi Apps](https://alice51849.github.io/ios-app-guide).
Corrections and additions are welcome via issues or pull requests.

## Validation

Install `requirements-dev.txt`, then run:

```sh
python scripts/build_family_travel_dataset.py --check
python scripts/validate.py --links
```

CI validates the JSON instance against its Draft 2020-12 schema, checks CSV/CSVW/DCAT
symmetry and safety invariants, and periodically verifies external references.
