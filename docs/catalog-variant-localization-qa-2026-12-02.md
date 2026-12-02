# Catalog variant localization and editorial save regression

Date: 2026-12-02 (America/Sao_Paulo).

## Changes

- Render translated skill checks through their existing `check_html` cache. The cache utility now handles the existing `(source, cache)` alias before string formatting.
- Include the selected skill/class source variant in the detail-page fallback notice. Translating the catalog name alone no longer hides an untranslated or stale variant.
- Render approved text feat prerequisites through the existing locale-aware tag, retaining English when the translation is stale. Localize the remaining skill-detail labels using existing messages.
- Resize race illustrations only when a new file is uploaded. Updating a racial rule no longer requires opening or rewriting a legacy illustration.
- Localize racial size and speed types. Show race distances in meters for PT-BR using the existing project convention of 0.3 m per foot, while retaining feet in English and in storage. Reach now renders its own field instead of repeating space.

No schema changes. English source records and translations remain separate. Private editorial content and database operations are outside this code change.

## Validation

- Full Django suite before the final prerequisite-template change: 143 tests passed.
- Focused variant, prerequisite, and image-upload tests after that change: 4 tests passed, including replacement-image resizing.
- Browser checks against a private local review catalog: 77 translated records passed EN/PT-BR/EN round trips at 1440 and 390 pixels, with rendered paragraph/table coverage and no page-wide horizontal overflow. An expanded content review is separate from the code tests.
- Diff whitespace check passed. GitHub CI and production verification must be recorded after publication; this report does not claim deployment.

Follow-up validation: five localization tests passed, including distinct space/reach, both language routes, legacy mobile redirects, zero/missing distances, and unchanged stored measurements. The expanded private browser run passed all 145 records/variants at both widths; the race display follow-up is checked separately after the new translations are loaded.
