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
  // Section 1 holds items that mirror measures used in lupus research and
  // clinics (patient global assessment, PROMIS domains, SLAQ-style symptoms,
  // medicine adherence). Section 2 is for wellbeing. Section 3 is a free brain dump.
  var daily = FormApp.create('Lupus Daily Check-in');
  daily.setDescription(
    'About 2 minutes. Part 1 = data doctors and studies use. ' +
    'Part 2 = feel-goods, just for you. Part 3 = brain dump, write anything. ' +
    'In Part 1, 0 = none or best and 10 = worst. Skip anything you are unsure of.');
  daily.setProgressBar(true);

  daily.addDateItem().setTitle('Date').setRequired(true);
  daily.addMultipleChoiceItem().setTitle('Who is logging?')
    .setChoiceValues(['Me', 'Parent', 'Together']).setRequired(true);

  // ----- PART 1: CORE -----
  daily.addPageBreakItem().setTitle('Part 1: Core data')
    .setHelpText('These match what doctors and lupus studies measure.');

  scale_(daily, 'Lupus activity (my overall rating)', 'Not active at all', 'Very active')
    .setHelpText('Your own overall rating of how active your lupus feels today. ' +
      'Called a "patient global assessment" in research.');
  scale_(daily, 'Fatigue', 'No fatigue', 'Exhausted');
  scale_(daily, 'Pain', 'No pain', 'Worst pain');
  scale_(daily, 'Pain got in the way of things', 'Not at all', 'Completely');
  daily.addCheckboxItem().setTitle('Where is the pain?')
    .setChoiceValues(['Hands / wrists', 'Knees', 'Ankles / feet', 'Elbows / shoulders',
      'Muscles', 'Head', 'Stomach'])
    .showOtherOption(true);
  daily.addMultipleChoiceItem().setTitle('Any joints visibly swollen?')
    .setChoiceValues(['No', 'Yes (say which in the brain dump)', 'Not sure']);
  daily.addTextItem().setTitle('Morning stiffness (minutes)')
    .setValidation(FormApp.createTextValidation().requireNumber().build());
  scale_(daily, 'Mood (0 = great, 10 = very low)', 'Great', 'Very low');
  scale_(daily, 'Anxiety / stress', 'Calm', 'Very stressed');

  daily.addMultipleChoiceItem().setTitle('Hydroxychloroquine (Plaquenil) today')
    .setHelpText('Missing this medicine is one of the strongest known flare risks.')
    .setChoiceValues(['Taken', 'Missed', 'Not prescribed']).setRequired(true);
  daily.addMultipleChoiceItem().setTitle('Other medicines today')
    .setChoiceValues(['All taken', 'Missed some', 'Missed all', 'None prescribed'])
    .setRequired(true);
  daily.addTextItem().setTitle('Which were missed, or any dose change?');

  daily.addTextItem().setTitle('Hours of sleep last night')
    .setValidation(FormApp.createTextValidation().requireNumber().build());
  scale_(daily, 'Sleep quality (0 = great, 10 = terrible)', 'Great', 'Terrible');

  daily.addMultipleChoiceItem().setTitle('School / activities today')
    .setChoiceValues(['Did everything', 'Cut back some', 'Missed part of the day',
      'Missed the whole day', 'No school or plans today']);

  daily.addTextItem().setTitle('Minutes in the sun')
    .setValidation(FormApp.createTextValidation().requireNumber().build());
  daily.addMultipleChoiceItem().setTitle('Sunscreen / sun protection')
    .setChoiceValues(['Yes', 'Partly', 'No', 'Stayed inside']);
  daily.addCheckboxItem().setTitle('Anything else going on?')
    .setChoiceValues(['Sick (cold, infection)', 'Big test or event', 'Social stress',
      'Lots of exercise', 'Period', 'Poor eating day']).showOtherOption(true);
  daily.addTextItem().setTitle('Temperature (if measured, °F)')
    .setValidation(FormApp.createTextValidation().requireNumber().build());

  daily.addCheckboxItem().setTitle('Symptoms today')
    .setHelpText('Starred items: call her care team if new. ' +
      'Take dated photos of rashes in the same light, next to a coin for scale.')
    .setChoiceValues(['Rash', 'Mouth or nose sores', 'Hair loss',
      'Fingers/toes turn white or blue in cold', 'Headache', 'Easy bruising',
      '* Fever', '* Swelling (legs, ankles, around eyes)', '* Foamy or dark urine',
      '* Chest pain when breathing deeply', '* Short of breath',
      '* Confusion or trouble thinking'])
    .showOtherOption(true);

  // ----- PART 2: FEEL-GOODS -----
  daily.addPageBreakItem().setTitle('Part 2: Feel-goods')
    .setHelpText('Just for you. Here 10 = BEST. All optional.');
  scaleUp_(daily, 'Energy for fun things', 'None', 'Lots');
  scaleUp_(daily, 'Felt connected to friends / family', 'Not at all', 'Very');
  daily.addTextItem().setTitle('Best part of today');
  daily.addTextItem().setTitle('Something I did that I am proud of');
  daily.addTextItem().setTitle('One thing I am grateful for');

  // ----- PART 3: BRAIN DUMP -----
  daily.addPageBreakItem().setTitle('Part 3: Brain dump');
  daily.addParagraphTextItem().setTitle('Brain dump')
    .setHelpText('Write anything at all: symptoms, feelings, theories, questions ' +
      'for the doctor, ideas to change this form, things to try. Messy is fine. ' +
      'We will sort it out later.');
  daily.addCheckboxItem().setTitle('Brain dump includes (optional, helps sorting later)')
    .setChoiceValues(['Symptom detail', 'Question for doctor', 'Hypothesis / idea to test',
      'Idea to change this form', 'Feelings', 'Something to follow up']);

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
  return form.addScaleItem().setTitle(title).setBounds(0, 10).setLabels(low, high);
}

function scaleUp_(form, title, low, high) {
  return scale_(form, title, low, high);  // same 0-10 scale; 10 = best (feel-goods)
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
      ['Date', 'Lupus activity (my overall rating)', 'Fatigue', 'Pain', 'Pain got in the way of things'], 3, 1);
    addLineChart_(t, dailySheet, 'Feel-goods (higher = better)',
      ['Date', 'Energy for fun things', 'Felt connected to friends / family'], 45, 1);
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
