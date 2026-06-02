# Card Ladder Auto-Comp Feature

## Purpose

Fill blank `Value` cells in card workbooks using Card Ladder's Sales History certification-number lookup.

This now uses the same browser-extension pattern as the UPS Incoming Package Tracker: normal Chrome opens the site, and the extension presses through the visible UI. Playwright is not used.

## Current Workbook

Source workbook:

`C:\Users\User\Downloads\Blez x mikey MASTER SHEET.xlsx`

Target sheet:

`612026`

Detected columns:

- `Certification Number`
- `Card`
- `Value`
- `Net`
- `NOTES`

## Current Row Readiness

Dry-run result:

- Blank `Value` rows found: `49`
- Runnable rows: `49`
- Skipped rows: `0`

All blank-value rows on `612026` currently have:

- a certification number
- a card title
- an inferable grading company from the title

## Automation Behavior

For each row, the Chrome extension:

1. Infer grading company from the `Card` text.
2. Open Card Ladder Sales History.
3. Click the `#` search mode beside `Search listing titles`.
4. Select the grading company.
5. Enter the certification number.
6. Read the Card Ladder value.
7. Stores the result in extension storage.
8. Downloads `cardladder-results.json`.
9. A local helper applies results into the workbook copy's `Value` column.

The original workbook is not overwritten.

## Local Feature Path

`C:\Users\User\Documents\Codex\2026-06-01\seller-determination\cardladder-autocomp`

## Commands

Prepare queue:

```powershell
& 'C:\Users\User\.cache\codex-runtimes\codex-primary-runtime\dependencies\node\bin\node.exe' cardladder-autocomp\src\prepare-cardladder-queue.mjs
```

Apply downloaded results:

```powershell
& 'C:\Users\User\.cache\codex-runtimes\codex-primary-runtime\dependencies\node\bin\node.exe' cardladder-autocomp\src\apply-cardladder-results.mjs --results "C:\path\to\cardladder-results.json"
```

Output workbook:

`C:\Users\User\Documents\Codex\2026-06-01\seller-determination\outputs\Blez x mikey MASTER SHEET - cardladder values.xlsx`

## Next Hardening Steps

- Confirm Card Ladder's exact live UI selectors during the first logged-in browser test.
- Add explicit audit columns:
  - `Comp Source`
  - `Comp Date`
  - `Comp Status`
  - `Comp Error`
- Add a pause/rate-limit setting so Card Ladder requests do not fire too aggressively.
- Add a retry/manual-review queue for certs Card Ladder does not resolve.
