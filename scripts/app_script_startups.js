/**
 * STARTUPS DATASET AUTOMATION SCRIPT
 * 
 * Instructions:
 * 1. Open your 'top 100 startups' Google Sheet.
 * 2. Go to Extensions > Apps Script.
 * 3. Delete existing code and paste this file.
 * 4. Save and Reload.
 */

// --- CONFIGURATION ---
const SHEET_NAME = '2015-top-100-analytics-startups';
const COL_NAME = 1;      // Column A
const COL_FUNDING = 4;   // Column D (Total Funding)
const COL_DATE = 5;      // Column E (Last Funding)
const COL_SYNC = 7;      // Column G (New column for "Synced At")

// --- TRIGGERS ---

function onEdit(e) {
    const sheet = e.source.getActiveSheet();
    if (sheet.getName() !== SHEET_NAME) return;

    const range = e.range;
    const row = range.getRow();
    const col = range.getColumn();

    if (row <= 1) return; // Skip Header

    if (col === COL_FUNDING) {
        validateFunding(sheet, row);
    } else if (col === COL_DATE) {
        validateDate(sheet, row);
    } else {
        validateRow(sheet, row);
    }
}

function onOpen() {
    const ui = SpreadsheetApp.getUi();
    ui.createMenu('Startups Admin')
        .addItem('Validate All Rows', 'validateAll')
        .addItem('Sync Valid Rows', 'syncRows')
        .addToUi();
}

// --- VALIDATION LOGIC ---

function validateRow(sheet, row) {
    const funding = sheet.getRange(row, COL_FUNDING).getValue();
    const dateVal = sheet.getRange(row, COL_DATE).getValue();

    let valid = true;

    // Rule 1: Funding must look like "$1.4B" check
    if (!isValidFunding(funding)) valid = false;

    // Rule 2: Date must be valid
    if (!(dateVal instanceof Date) && isNaN(Date.parse(dateVal))) valid = false;

    // UX Feedback
    const wholeRow = sheet.getRange(row, 1, 1, 6); // A to F
    if (valid) {
        wholeRow.setBackground('#d9ead3'); // Light Green
    } else {
        wholeRow.setBackground('#f4cccc'); // Light Red
    }
}

function isValidFunding(val) {
    if (!val) return false;
    const s = val.toString();
    // Must contain $ and either M or B or k
    // Regex: Starts with optional $, number, ends with M/B/k
    // Keeping it simple: just check for currency symbol
    if (s.indexOf('$') === -1) return false;
    if (s.indexOf('M') === -1 && s.indexOf('B') === -1 && s.indexOf('k') === -1) return false;
    return true;
}

function validateFunding(sheet, row) {
    const cell = sheet.getRange(row, COL_FUNDING);
    const val = cell.getValue();

    if (!isValidFunding(val)) {
        cell.setBackground('red');
        SpreadsheetApp.getUi().alert('Invalid Funding Format! Use format like "$1.5B" or "$500M"');
    } else {
        cell.setBackground('white');
    }
    validateRow(sheet, row);
}

function validateDate(sheet, row) {
    const cell = sheet.getRange(row, COL_DATE);
    const val = cell.getValue();

    // Google Sheets returns Date objects for date cells usually
    if (!(val instanceof Date)) {
        // Try to parse string
        if (isNaN(Date.parse(val))) {
            cell.setBackground('red');
            SpreadsheetApp.getUi().alert('Invalid Date!');
        } else {
            cell.setBackground('white');
        }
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

function syncRows() {
    const sheet = SpreadsheetApp.getActiveSpreadsheet().getSheetByName(SHEET_NAME);
    const lastRow = sheet.getLastRow();
    // Ensure Header
    sheet.getRange(1, COL_SYNC).setValue("Synced At");

    let count = 0;
    for (let i = 2; i <= lastRow; i++) {
        const bg = sheet.getRange(i, 1).getBackground();
        const syncCell = sheet.getRange(i, COL_SYNC);

        if (bg === '#d9ead3' && syncCell.getValue() === "") {
            syncCell.setValue(new Date().toISOString());
            count++;
        }
    }
    SpreadsheetApp.getUi().alert(`Synced ${count} startups.`);
}
