# Task 7 Extra: Startups Automation Script

**Script File**: `scripts/app_script_startups.js`

## Installation
1.  Open your "Top 100 Startups" Google Sheet.
2.  Go to **Extensions > Apps Script**.
3.  Paste the code from `scripts/app_script_startups.js`.
4.  Save and Reload.

## Features
-   **Funding Validation**: Enforces "Business Format" (e.g., must have `$` and `M/B`).
    -   *Try typing "1000" -> Red Error.*
    -   *Typing "$100M" -> Green Success.*
-   **Date Validation**: Ensures `Last Funding` is a valid date.
-   **Sync**: Marks rows in Column G.
