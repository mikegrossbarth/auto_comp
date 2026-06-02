# Auto Comp Console

Desktop control surface for the full comp workflow.

The intended polished flow is:

1. Open this desktop app.
2. Load the card workbook.
3. Click `Run All Comps`.
4. The Chrome extension picks up the command through the local bridge.
5. Card Ladder runs in normal Chrome.
6. Results stream back into the desktop app.
7. ALT and CY adapters plug into the same run pipeline next.
8. Automatic Sheet Review rules determine eligible buyers and payout rates.
9. The app recommends the best company and estimated payout per card.

## Local Bridge

The desktop app starts:

`http://127.0.0.1:8765`

The Card Ladder extension polls:

`GET /command`

It posts each value to:

`POST /result/cardladder`

It marks source completion with:

`POST /finish/cardladder`

## Launch

Double-click:

`Run All Comps.bat`

or run:

```powershell
& 'C:\Users\User\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' app.py
```

## Chrome Extension

Load this folder as an unpacked extension:

`C:\Users\User\Documents\Codex\2026-06-01\seller-determination\cardladder-autocomp\extension`

The extension must stay enabled. It does not need Playwright.

## Current State

Implemented:

- desktop app shell
- workbook loading
- local bridge
- `Run All Comps` command dispatch
- Card Ladder extension bridge polling
- Card Ladder result streaming
- output workbook writing

Staged next:

- ALT source adapter
- CY source adapter
- automatic sheet review payout/routing integration
- real per-company payout table from review rules
