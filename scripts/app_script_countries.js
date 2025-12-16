/**
 * COUNTRIES DATASET AUTOMATION SCRIPT
 * 
 * Instructions:
 * 1. Open your 'countries' Google Sheet.
 * 2. Go to Extensions > Apps Script.
 * 3. Delete existing code and paste this file.
 * 4. Save and Reload.
 */

// --- CONFIGURATION ---
const SHEET_NAME = 'countries';
const COL_CODE = 1; // A
const COL_LAT = 2;  // B
const COL_LON = 3;  // C
const COL_NAME = 4; // D

// --- TRIGGERS ---

function onEdit(e) {
    const sheet = e.source.getActiveSheet();
    if (sheet.getName() !== SHEET_NAME) return;

    const range = e.range;
    const row = range.getRow();

    if (row <= 1) return;

    validateRow(sheet, row);
}

function onOpen() {
    const ui = SpreadsheetApp.getUi();
    ui.createMenu('Countries Admin')
        .addItem('Validate All Rows', 'validateAll')
        .addToUi();
}

// --- VALIDATION LOGIC ---

function validateRow(sheet, row) {
    const lat = sheet.getRange(row, COL_LAT).getValue();
    const lon = sheet.getRange(row, COL_LON).getValue();

    let valid = true;

    // Rule 1: Latitude must be -90 to 90
    if (isNaN(lat) || lat < -90 || lat > 90) valid = false;

    // Rule 2: Longitude must be -180 to 180
    if (isNaN(lon) || lon < -180 || lon > 180) valid = false;

    // UX Feedback
    const wholeRow = sheet.getRange(row, 1, 1, 4);
    if (valid) {
        wholeRow.setBackground('#d9ead3'); // Green
    } else {
        wholeRow.setBackground('#f4cccc'); // Red
    }
}

function validateAll() {
    const sheet = SpreadsheetApp.getActiveSpreadsheet().getSheetByName(SHEET_NAME);
    const lastRow = sheet.getLastRow();
    for (let i = 2; i <= lastRow; i++) {
        validateRow(sheet, i);
    }
}
