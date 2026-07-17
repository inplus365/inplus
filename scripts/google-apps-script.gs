/**
 * INPLUS 웹사이트 폼 접수를 구글 스프레드시트에 자동으로 기록하는 스크립트입니다.
 *
 * 설정 방법은 저장소의 SETUP-SHEETS.md 를 참고하세요.
 * 이 파일은 구글 스프레드시트의 [확장 프로그램] > [Apps Script] 에 그대로 붙여넣으면 됩니다.
 */

function doPost(e) {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var params = e.parameter;
  var sheetName = params.formType || '기타문의';

  var sheet = ss.getSheetByName(sheetName);
  if (!sheet) {
    sheet = ss.insertSheet(sheetName);
  }

  if (sheet.getLastRow() === 0) {
    var headers = ['접수일시'];
    for (var key in params) {
      if (key !== 'formType') headers.push(key);
    }
    sheet.appendRow(headers);
    sheet.getRange(1, 1, 1, headers.length).setFontWeight('bold');
  }

  var headerRow = sheet.getRange(1, 1, 1, sheet.getLastColumn()).getValues()[0];
  var row = headerRow.map(function (header) {
    if (header === '접수일시') return new Date();
    return params[header] || '';
  });
  sheet.appendRow(row);

  return ContentService.createTextOutput(
    JSON.stringify({ result: 'success' })
  ).setMimeType(ContentService.MimeType.JSON);
}
