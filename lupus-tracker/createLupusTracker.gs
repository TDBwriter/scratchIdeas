/**
 * Lupus Tracker: builds two Google Forms that feed one Google Sheet.
 *
 *   1. "Daily Check-in"  - about 2 minutes, every day
 *   2. "Lab Results"     - after each blood or urine test
 *
 * Plus a "Trends" tab with charts and an "Experiments" tab for Phase A2.
 *
 * HOW TO RUN (one time, about 3 minutes):
 *   1. Go to https://script.google.com and click "New project".
 *   2. Delete the sample code, paste this whole file, and click Save.
 *   3. Choose the function "createLupusTracker" in the toolbar and click Run.
 *   4. Approve the permissions (it creates Forms and a Sheet in YOUR Drive only).
 *   5. Open View > Logs (or "Execution log") to get the links.
 *
 * Running it again creates a second, separate set. It never deletes anything.
 */

function createLupusTracker() {
  var ss = SpreadsheetApp.create('Lupus Tracker – Data');

  // ---------- FORM 1: DAILY CHECK-IN ----------
  var daily = FormApp.create('Lupus Daily Check-in');
  daily.setDescription(
    'About 2 minutes. Scales: 0 = none or best, 10 = worst. ' +
    'Skip anything you are unsure of. Consistency beats completeness.');
  daily.setProgressBar(true);

  daily.addDateItem().setTitle('Date').setRequired(true);
  daily.addMultipleChoiceItem().setTitle('Who is logging?')
    .setChoiceValues(['Me', 'Parent', 'Together']).setRequired(true);

  daily.addSectionHeaderItem().setTitle('How I feel');
  scale_(daily, 'Fatigue', 'No fatigue', 'Exhausted');
  scale_(daily, 'Pain', 'No pain', 'Worst pain');
  daily.addCheckboxItem().setTitle('Where is the pain?')
    .setChoiceValues(['Hands / wrists', 'Knees', 'Ankles / feet', 'Elbows / shoulders',
      'Muscles', 'Chest (call doctor if new)', 'Head', 'Stomach'])
    .showOtherOption(true);
  daily.addTextItem().setTitle('Morning stiffness (minutes)')
    .setValidation(FormApp.createTextValidation().requireNumber().build());
  scale_(daily, 'Mood', 'Great', 'Very low');
  scale_(daily, 'Anxiety / stress', 'Calm', 'Very stressed');

  daily.addSectionHeaderItem().setTitle('Sleep');
  daily.addTextItem().setTitle('Hours of sleep last night')
    .setValidation(FormApp.createTextValidation().requireNumber().build());
  scale_(daily, 'Sleep quality (0 = great, 10 = terrible)', 'Great', 'Terrible');

  daily.addSectionHeaderItem().setTitle('Medicines');
  daily.addMultipleChoiceItem().setTitle('Medicines today')
    .setChoiceValues(['All taken', 'Missed some', 'Missed all']).setRequired(true);
  daily.addTextItem().setTitle('Which were missed, or any dose change?');

  daily.addSectionHeaderItem().setTitle('Possible triggers');
  daily.addTextItem().setTitle('Minutes in the sun')
    .setValidation(FormApp.createTextValidation().requireNumber().build());
  daily.addMultipleChoiceItem().setTitle('Sunscreen / sun protection')
    .setChoiceValues(['Yes', 'Partly', 'No', 'Stayed inside']);
  daily.addCheckboxItem().setTitle('Anything else going on?')
    .setChoiceValues(['Sick (cold, infection)', 'Big test or event', 'Social stress',
      'Lots of exercise', 'Period', 'Poor eating day']).showOtherOption(true);
  daily.addTextItem().setTitle('Temperature (if measured, °F)')
    .setValidation(FormApp.createTextValidation().requireNumber().build());

  daily.addSectionHeaderItem().setTitle('Things I can see')
    .setHelpText('Take dated photos of rashes in the same light, next to a coin for scale.');
  daily.addCheckboxItem().setTitle('Visible symptoms today')
    .setChoiceValues(['Rash', 'Mouth or nose sores', 'Hair loss',
      'Swelling (legs, ankles, around eyes)', 'Foamy or dark urine',
      'Fingers/toes turn white or blue in cold'])
    .showOtherOption(true);

  daily.addParagraphTextItem().setTitle('Notes, observations, hypotheses');

  daily.setDestination(FormApp.DestinationType.SPREADSHEET, ss.getId());

  // ---------- FORM 2: LAB RESULTS ----------
  var labs = FormApp.create('Lupus Lab Results');
  labs.setDescription(
    'Copy numbers from the patient portal or lab report. ' +
    'Leave blank anything that was not tested.');

  labs.addDateItem().setTitle('Date of test').setRequired(true);
  num_(labs, 'C3 (mg/dL)', 'Usually DROPS when lupus is active');
  num_(labs, 'C4 (mg/dL)', 'Usually DROPS when lupus is active');
  num_(labs, 'Anti-dsDNA', 'Often RISES when lupus is active. Note the units below.');
  num_(labs, 'Urine protein/creatinine ratio', 'Kidney marker');
  num_(labs, 'Creatinine (mg/dL)', 'Kidney function');
  num_(labs, 'White blood cells (WBC)', '');
  num_(labs, 'Hemoglobin (g/dL)', '');
  num_(labs, 'Platelets', '');
  num_(labs, 'ESR', 'Inflammation');
  num_(labs, 'CRP', 'Inflammation');
  labs.addTextItem().setTitle('Blood pressure (e.g. 110/70)');
  num_(labs, 'Weight', '');
  labs.addParagraphTextItem().setTitle('Other results, units, or what the doctor said');

  labs.setDestination(FormApp.DestinationType.SPREADSHEET, ss.getId());

  // ---------- TIDY THE SHEET ----------
  SpreadsheetApp.flush();
  Utilities.sleep(3000);  // give the response tabs time to appear

  var dailySheet = findResponseSheet_(ss, daily);
  var labSheet = findResponseSheet_(ss, labs);
  if (dailySheet) dailySheet.setName('Daily Log').setFrozenRows(1);
  if (labSheet) labSheet.setName('Labs').setFrozenRows(1);

  var blank = ss.getSheetByName('Sheet1');
  if (blank && ss.getSheets().length > 1) ss.deleteSheet(blank);

  buildTrends_(ss, dailySheet, labSheet);
  buildExperiments_(ss);

  Logger.log('DONE. Bookmark these:');
  Logger.log('Daily check-in form: ' + daily.getPublishedUrl());
  Logger.log('Lab results form:    ' + labs.getPublishedUrl());
  Logger.log('Spreadsheet:         ' + ss.getUrl());
  Logger.log('To collaborate: share the Sheet (and Forms, via "Add collaborators") with each parent.');
}

// ---------- helpers ----------

function scale_(form, title, low, high) {
  form.addScaleItem().setTitle(title).setBounds(0, 10).setLabels(low, high);
}

function num_(form, title, help) {
  var item = form.addTextItem().setTitle(title)
    .setValidation(FormApp.createTextValidation().requireNumber().build());
  if (help) item.setHelpText(help);
}

function findResponseSheet_(ss, form) {
  var formUrl = form.getEditUrl().replace(/\/edit.*$/, '');
  var sheets = ss.getSheets();
  for (var i = 0; i < sheets.length; i++) {
    var u = sheets[i].getFormUrl();
    if (u && u.replace(/\/(edit|viewform).*$/, '') === formUrl) return sheets[i];
  }
  return null;
}

function colOf_(sheet, header) {
  var headers = sheet.getRange(1, 1, 1, sheet.getLastColumn()).getValues()[0];
  return headers.indexOf(header) + 1;  // 0 if missing
}

function buildTrends_(ss, dailySheet, labSheet) {
  var t = ss.insertSheet('Trends');
  t.getRange('A1').setValue('Charts update automatically as forms are submitted. ' +
    'Sort the Daily Log and Labs tabs by date if entries were added out of order.');

  if (dailySheet) {
    addLineChart_(t, dailySheet, 'Symptoms over time',
      ['Date', 'Fatigue', 'Pain', 'Mood', 'Anxiety / stress'], 3, 1);
    addLineChart_(t, dailySheet, 'Sleep and sun',
      ['Date', 'Hours of sleep last night', 'Minutes in the sun'], 3, 9);
  }
  if (labSheet) {
    addLineChart_(t, labSheet, 'Complement C3 / C4 (drops = activity)',
      ['Date of test', 'C3 (mg/dL)', 'C4 (mg/dL)'], 24, 1);
    addLineChart_(t, labSheet, 'Anti-dsDNA and urine protein',
      ['Date of test', 'Anti-dsDNA', 'Urine protein/creatinine ratio'], 24, 9);
  }
}

function addLineChart_(target, source, title, headers, row, col) {
  var builder = target.newChart().asLineChart().setTitle(title)
    .setPosition(row, col, 0, 0).setOption('width', 560).setOption('height', 340)
    .setOption('interpolateNulls', true);
  var added = 0;
  headers.forEach(function (h) {
    var c = colOf_(source, h);
    if (c > 0) { builder.addRange(source.getRange(1, c, 1000, 1)); added++; }
  });
  if (added >= 2) {
    builder.setNumHeaders(1).setMergeStrategy(Charts.ChartMergeStrategy.MERGE_COLUMNS);
    target.insertChart(builder.build());
  }
}

function buildExperiments_(ss) {
  var e = ss.insertSheet('Experiments');
  var rows = [
    ['Question / hypothesis', 'What I change (one thing)', 'What I measure', 'Start date',
     'End date', 'Result', 'Talked to doctor?'],
    ['Example: Does more than 30 min of sun raise my fatigue 1–3 days later?',
     'Nothing: observe only', 'Fatigue score vs. Minutes in the sun', '', '', '', ''],
    ['Example: Does 9+ hours of sleep lower next-day pain?',
     'Earlier bedtime for 2 weeks', 'Pain, Fatigue', '', '', '', '']
  ];
  e.getRange(1, 1, rows.length, rows[0].length).setValues(rows);
  e.getRange(1, 1, 1, rows[0].length).setFontWeight('bold');
  e.setFrozenRows(1);
  e.setColumnWidth(1, 380);
  e.getRange('A6').setValue(
    'Rule: never change medicines as an experiment. Medicine changes go through her rheumatologist.');
}
