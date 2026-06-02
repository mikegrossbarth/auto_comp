# Auto Comp

Auto Comp is a desktop + Chrome extension workflow for pulling Card Ladder comps into card workbooks.

## What it does

- Opens Card Ladder Sales History in normal Chrome.
- Searches by grading company and certification number.
- Pulls the Card Ladder value with OCR.
- Extracts the most recent visible comps, up to 5.
- Calculates the `Comps` average from however many comp prices are visible.
- Writes results back into the workbook through the desktop app.

## Main pieces

- `comp-orchestrator/` - desktop app and local bridge.
- `cardladder-autocomp/extension/` - Chrome extension.
- `outputs/` - docs and sample/test workbook artifacts.

## Launch

Use the no-console launcher:

`comp-orchestrator/Run All Comps.vbs`

For a one-row test:

`comp-orchestrator/Run One Row Card Ladder Test.vbs`

## Chrome extension

Load this folder as an unpacked Chrome extension:

`cardladder-autocomp/extension`

Reload the extension after code changes.
