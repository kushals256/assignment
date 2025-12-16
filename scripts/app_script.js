/**
 * TITANIC PASSENGER AUTOMATION & VALIDATION SCRIPT
 * 
 * Instructions:
 * 1. Open your Google Sheet.
 * 2. Go to Extensions > Apps Script.
 * 3. Delete existing code and paste this entire file.
 * 4. Save and Reload your Sheet.
 */

// --- CONFIGURATION ---
const SHEET_NAME = 'titanic';
const COL_NAME = 4; // Column D (Name)
const COL_SEX = 5;  // Column E (Sex)
const COL_AGE = 6;  // Column F (Age)
const COL_SYNC = 27; // Column AA (New column for "Synced At" status)

// --- TRIGGERS ---

/**
 * Triggered automatically when the user edits a cell.
 * Validates data in real-time.
 */
function onEdit(e) {
    const sheet = e.source.getActiveSheet();
    if (sheet.getName() !== SHEET_NAME) return;

    const range = e.range;
    const row = range.getRow();
    const col = range.getColumn();

    // Only validate data rows (skip header)
    if (row <= 1) return;

    // Check validation rules based on column
    if (col === COL_AGE) {
        validateAge(sheet, row);
    } else if (col === COL_SEX) {
        validateSex(sheet, row);
    } else {
        // General check if row is complete
        validateRow(sheet, row);
    }
}

/**
 * Creates a custom menu in the Google Sheet.
 */
function onOpen() {
    const ui = SpreadsheetApp.getUi();
    ui.createMenu('Titanic Admin')
        .addItem('Register New Passengers (Sync)', 'registerNewPassengers')
        .addItem('Validate All Rows', 'validateAll')
        .addToUi();
}

// --- VALIDATION LOGIC ---

function validateRow(sheet, row) {
    const age = sheet.getRange(row, COL_AGE).getValue();
    const sex = sheet.getRange(row, COL_SEX).getValue();
    const name = sheet.getRange(row, COL_NAME).getValue();

    let valid = true;

    // Rule 1: Name required
    if (!name || name === "") valid = false;

    // Rule 2: Age must be number > 0.
    // Note: Allow empty age if we treat it as null, but let's be strict for demo.
    if (isNaN(age) || age < 0) valid = false;

    // Rule 3: Sex must be male/female
    if (sex) {
        const s = sex.toString().toLowerCase();
        if (s !== 'male' && s !== 'female') valid = false;
    }

    // UX Feedback
    const wholeRow = sheet.getRange(row, 1, 1, 26); // A to Z
    if (valid) {
        wholeRow.setBackground('#d9ead3'); // Light Green
    } else {
        wholeRow.setBackground('#f4cccc'); // Light Red
    }
}

function validateAge(sheet, row) {
    const cell = sheet.getRange(row, COL_AGE);
    const val = cell.getValue();
    if (isNaN(val) || val < 0) {
        cell.setBackground('red');
        SpreadsheetApp.getUi().alert('Invalid Age! Must be a positive number.');
    } else {
        cell.setBackground('white');
    }
    validateRow(sheet, row);
}

function validateSex(sheet, row) {
    const cell = sheet.getRange(row, COL_SEX);
    const val = cell.getValue().toString().toLowerCase();

    if (val !== 'male' && val !== 'female' && val !== '') {
        cell.setBackground('red');
        SpreadsheetApp.getUi().alert('Invalid Sex! Must be "male" or "female".');
    } else {
        cell.setBackground('white');
    }
    validateRow(sheet, row);
}

function validateAll() {
    const sheet = SpreadsheetApp.getActiveSpreadsheet().getSheetByName(SHEET_NAME);
    const lastRow = sheet.getLastRow();
    for (let i = 2; i <= lastRow; i++) {
        validateRow(sheet, i);
    }
}

// --- SYNC / REGISTRATION ---

/**
 * Simulates pushing valid rows to the Database/ETL.
 * Marks rows as "Synced" with a timestamp.
 */
function registerNewPassengers() {
    const sheet = SpreadsheetApp.getActiveSpreadsheet().getSheetByName(SHEET_NAME);
    const lastRow = sheet.getLastRow();
    let syncCount = 0;

    // Ensure header for Sync column exists
    sheet.getRange(1, COL_SYNC).setValue("Synced At");

    for (let i = 2; i <= lastRow; i++) {
        const syncCell = sheet.getRange(i, COL_SYNC);
        const isSynced = syncCell.getValue();

        // Skip if already synced
        if (isSynced && isSynced !== "") continue;

        // Check validation (Green check)
        // We can infer validity or check background color
        const bg = sheet.getRange(i, 1).getBackground();

        if (bg === '#d9ead3') { // If Green (Valid)
            // "Push" to DB (Simulated)
            const timestamp = new Date();
            syncCell.setValue(timestamp.toISOString());
            syncCount++;
        }
    }

    SpreadsheetApp.getUi().alert(`Sync Complete! Registered ${syncCount} new passengers.`);
}
