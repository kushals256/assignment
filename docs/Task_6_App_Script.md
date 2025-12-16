# Task 6: Google App Script Automation

**Status**: Ready for Deployment
**Date**: 2025-12-15

## 1. Overview
We have created a Google Apps Script (`scripts/app_script.js`) to automate data quality and synchronization signaling directly within your Google Sheet.

**Features:**
-   **Real-time Validation**: Validates `Age`, `Sex`, and `Name` as you type.
-   **Visual Feedback**: Turns rows **Green** (Valid) or **Red** (Invalid).
-   **Registration Simulation**: A custom menu to "Register" (mark) valid rows for the ETL pipeline.

## 2. Installation Guide (Action Required)

### Step 1: Open Script Editor
1.  Open your Titanic Google Sheet (`1ABSea6uO4ynL0FuZNz6mQ6V_E1r8...`).
2.  Click on **Extensions** > **Apps Script** in the top menu.

### Step 2: Paste Code
1.  Delete any code currently in the editor (e.g., `function myFunction() {...}`).
2.  Open the file `scripts/app_script.js` from this project.
3.  **Copy** the entire content.
4.  **Paste** it into the Google Apps Script editor.
5.  Click the floppy disk icon (💾) or `Cmd+S` to **Save**. Name the project "TitanicAutomation".

### Step 3: Reload and Authorize
1.  Go back to your Google Sheet tab.
2.  Refresh the page (`Cmd+R`).
3.  Wait a few seconds. You should see a new menu item: **Titanic Admin**.
4.  Click **Titanic Admin** > **Valide All Rows**.
5.  **Authorization**: Google will ask for permission.
    -   Click **Continue**.
    -   Choose your account.
    -   Click **Advanced** (at the bottom).
    -   Click **Go to TitanicAutomation (unsafe)**.
    -   Click **Allow**.

## 3. How to Use

### Auto-Registration Workflow
1.  **Add a Passenger**: Scroll to the bottom and add a new row.
    -   test with `Age: -5` -> Watch it turn Red.
    -   Fix to `Age: 25`.
2.  **Sync**: When ready, click **Titanic Admin** > **Register New Passengers (Sync)**.
3.  **Result**: The script will add a timestamp to Column AA ("Synced At") for all valid green rows. This marks them as ready for the Python ETL to pick up (if we added incremental logic there).
