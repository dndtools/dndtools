# Catalog variant localization and editorial save regression

Date: 2026-12-02 (America/Sao_Paulo).

## Changes

- Render translated skill checks through their existing `check_html` cache. The cache utility now handles the existing `(source, cache)` alias before string formatting.
- Include the selected skill/class source variant in the detail-page fallback notice. Translating the catalog name alone no longer hides an untranslated or stale variant.
- Render approved text feat prerequisites through the existing locale-aware tag, retaining English when the translation is stale. Localize the remaining skill-detail labels using existing messages.
- Resize race illustrations only when a new file is uploaded. Updating a racial rule no longer requires opening or rewriting a legacy illustration.

No schema changes. English source records and translations remain separate. Private editorial content and database operations are outside this code change.

## Validation

- Full Django suite before the final prerequisite-template change: 143 tests passed.
- Focused variant, prerequisite, and image-upload tests after that change: 4 tests passed, including replacement-image resizing.
- Browser checks against a private local review catalog: 77 translated records passed EN/PT-BR/EN round trips at 1440 and 390 pixels, with rendered paragraph/table coverage and no page-wide horizontal overflow. An expanded content review is separate from the code tests.
- Diff whitespace check passed. GitHub CI and production verification must be recorded after publication; this report does not claim deployment.
