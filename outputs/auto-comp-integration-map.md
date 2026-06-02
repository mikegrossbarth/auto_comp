# Auto Comp Integration Map

## Current Building Blocks

### Incoming Package Tracker

Source:
`C:\Users\User\Documents\Codex\2026-05-26\incoming-package-tracker`

What it already does:
- Tracks inbound packages through a Google Sheets workflow.
- Uses a UPS My Choice Chrome extension to sync visible inbound shipments.
- Adds a purchase ledger and routing rules layer through Apps Script.
- Matches packages to purchases by tracking number first, then seller/date clues.

Important existing pieces:
- `ups-my-choice-extension\`
- `scripts\ups_my_choice_ingest.gs`
- `scripts\package_contents_workflow.gs`
- `scripts\dashboard_cleanup.gs`

Best role in the combined system:
- The logistics and receiving backbone.
- Knows what is coming in, from whom, when, and where it should go.

### Convert Photos to Spreadsheet

Source:
`C:\Users\User\Documents\Codex\2026-05-27\photo_to_sheet_conversion`

What it already does:
- Desktop OCR workflow for graded card photos.
- Handles single-card and multi-card photos.
- Extracts card rows and exports `.xlsx` or `.csv`.
- Uses cert extraction patterns from the live comps tooling.

Important existing pieces:
- `app\ocr_app.py`
- `app\multi_card_extraction.py`
- `app\xlsx_export.py`
- `app\live_comps_ocr\cert_extraction.py`

Best role in the combined system:
- Turns received package contents into structured inventory rows.
- Bridges the physical world into the spreadsheet/review world.

### Automatic Sheet Review

Source:
`C:\Users\User\Documents\Codex\2026-05-21\automatic-sheet-review\Sheet Filtering Tool`

What it already does:
- Chrome extension that reviews Google Sheet rows.
- Applies saved buy/filter rules.
- Supports native filters plus external Google Keep or Google Sheets rule sources.
- Colors accepted rows green and duplicate accepted rows yellow.
- Parses card descriptions, sports, players, grades, price ranges, block rules, and duplicates.

Important existing pieces:
- `src\rules-engine.js`
- `src\sheets-content.js`
- `src\default-filters.js`
- `tests\rules-engine.test.js`

Best role in the combined system:
- The decision layer for card rows.
- Determines whether a seller's offered cards or received inventory should pass review.

## Proposed Combined Workflow

### 1. Seller / Purchase Intake

Input sources:
- Manual purchase ledger entry.
- Marketplace order pages.
- Claim screenshots.
- Seller messages.
- Future browser capture tools.

Output:
- A normalized `Purchase Ledger` row:
  - purchase date
  - platform
  - seller handle
  - seller name
  - order or claim ID
  - item summary
  - amount
  - tracking number
  - expected destination
  - notes

### 2. Package Tracking

Existing tool:
- Incoming Package Tracker

Output:
- A package row matched to purchase ledger data.
- Confidence score and review status when the match is imperfect.

### 3. Receiving / Photo Capture

Existing tool:
- Convert Photos to Spreadsheet

Output:
- Structured card rows:
  - player
  - year
  - product
  - card number or serial
  - grade company
  - grade
  - cert number
  - image/source batch

Needed bridge:
- Add purchase/package metadata to exported OCR rows:
  - seller handle
  - package row
  - tracking number
  - purchase ledger row
  - received date
  - batch ID

### 4. Automatic Review

Existing tool:
- Sheet Filtering Tool

Output:
- Accepted rows.
- Duplicate warnings.
- Rejected or uncolored rows needing human review.

Needed bridge:
- Standardize OCR export columns so the review extension can parse them without manual cleanup.
- Add optional review output columns:
  - review result
  - matched rule
  - duplicate key
  - needs team review
  - rejection reason

### 5. Seller Scorecard

New layer to build:
- Seller-level scoring and status.

Inputs:
- Purchase ledger rows.
- Package delivery/match results.
- OCR extracted card rows.
- Automatic sheet review results.
- Manual dispute/issue notes.

Seller-level output:
- `Trusted`
- `Normal`
- `Watch`
- `Avoid`
- `Needs review`

Suggested score factors:
- Shipment match confidence.
- Time from purchase to tracking.
- Time from tracking to delivery.
- Percent of cards accepted by automatic review.
- Duplicate/problem card rate.
- Missing or incorrect item rate.
- Manual issue count.
- Refund/dispute history.
- Average purchase amount and volume.

## First Missing Pieces To Build

### A. Canonical Data Schema

Create one shared column contract for:
- purchases
- packages
- received card rows
- review results
- seller scorecards

This prevents every tool from needing one-off cleanup logic.

### B. Seller Scorecard Sheet

Create a new sheet/tab that rolls up all activity by seller:
- seller handle
- seller name
- platform
- packages received
- purchases matched
- cards received
- cards accepted
- cards rejected
- duplicate warnings
- total spend
- issue count
- seller score
- seller status
- last activity
- notes

### C. OCR Export Enrichment

Update the photo-to-spreadsheet workflow so exported rows can carry source metadata:
- batch ID
- package/tracking lookup
- seller lookup
- received date

### D. Review Result Export

Update the sheet review extension so results are written into explicit columns, not only cell colors.

This makes later automation possible because Apps Script can read a cell value more reliably than a fill color.

### E. Control Surface

Likely best first version:
- Google Sheets remains the central operating surface.
- Chrome extensions and desktop OCR tools feed it.
- Apps Script performs matching, rollups, and seller status updates.

Later version:
- A local or web dashboard can sit above the sheets once the workflow stabilizes.

## Recommended Build Order

1. Define canonical columns.
2. Add seller scorecard tab to the package tracker Apps Script.
3. Add explicit review result columns to Automatic Sheet Review.
4. Update OCR export to include package/seller metadata fields.
5. Add an Apps Script rollup that combines ledger, packages, OCR rows, and review results.
6. Add alerts or routing rules based on seller status.

## Open Decisions

- Should Google Sheets be the source of truth for v1?
- Should seller scoring be based on received inventory only, or also pre-purchase/sourcing behavior?
- Should the system decide seller trust globally, or per platform?
- Should the review tool write only pass/fail, or detailed rule/reason output?
- Should OCR import be manual upload, watched folder, or direct push to Google Sheets?
