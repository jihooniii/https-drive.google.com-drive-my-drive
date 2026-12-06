// =====================================================================
// 부동산 고객관리: 카카오톡 '나와의 채팅'으로 아침 브리핑 보내기
// 이 코드는 [고객관리 CRM] 시트의 Apps Script에 붙여넣어 사용합니다.
// 카카오 키와 토큰은 이 스크립트 안(스크립트 속성)에만 저장됩니다.
// =====================================================================

// ----- 설정: 아래 4개 값만 채우세요 -----
const KAKAO_REST_KEY = '여기에_REST_API_키_붙여넣기';
const KAKAO_CLIENT_SECRET = '';   // 카카오에서 Client Secret을 '사용함'으로 했을 때만 입력
const WEB_APP_URL = '여기에_웹앱_URL_붙여넣기';  // 배포 후 받은 https://script.google.com/macros/s/.../exec
const SEND_HOUR = 8;              // 매일 카톡 받을 시각 (0~23, 예: 8 = 오전 8시대)

// ----- 이하 수정할 필요 없음 -----
const BRIEF_SHEET = '브리핑';
const TZ = 'Asia/Seoul';

function props_() {
  return PropertiesService.getScriptProperties();
}

// [1단계] 카카오 로그인 링크 만들기: 실행 후 '실행 로그'에 나온 링크를 브라우저에서 엽니다.
function step1_카카오로그인링크() {
  const state = Utilities.getUuid();
  props_().setProperty('OAUTH_STATE', state);
  const url = 'https://kauth.kakao.com/oauth/authorize'
    + '?client_id=' + encodeURIComponent(KAKAO_REST_KEY)
    + '&redirect_uri=' + encodeURIComponent(WEB_APP_URL)
    + '&response_type=code'
    + '&scope=talk_message'
    + '&state=' + state;
  Logger.log('아래 링크를 복사해서 브라우저 주소창에 붙여넣으세요:\n\n' + url);
}

// 카카오 로그인 후 돌아오는 곳 (웹 앱). 직접 실행하지 않습니다.
function doGet(e) {
  const p = (e && e.parameter) || {};
  if (p.error) {
    return page_('연결이 취소되었습니다', p.error_description || p.error);
  }
  if (!p.code) {
    return page_('부동산 고객관리', '이 페이지는 카카오 연결에만 쓰입니다.');
  }
  if (p.state !== props_().getProperty('OAUTH_STATE')) {
    return page_('연결 실패', 'step1_카카오로그인링크를 다시 실행해서 새 링크로 시도해 주세요.');
  }
  const payload = {
    grant_type: 'authorization_code',
    client_id: KAKAO_REST_KEY,
    redirect_uri: WEB_APP_URL,
    code: p.code
  };
  if (KAKAO_CLIENT_SECRET) payload.client_secret = KAKAO_CLIENT_SECRET;
  const res = UrlFetchApp.fetch('https://kauth.kakao.com/oauth/token', {
    method: 'post', payload: payload, muteHttpExceptions: true
  });
  const j = JSON.parse(res.getContentText());
  if (!j.refresh_token) {
    return page_('연결 실패', '카카오 응답: ' + res.getContentText());
  }
  saveTokens_(j);
  props_().deleteProperty('OAUTH_STATE');
  return page_('카카오톡 연결 완료',
    '이 창을 닫고 Apps Script로 돌아가 step2_테스트전송 을 실행하세요.');
}

// [2단계] 테스트 메시지 보내기
function step2_테스트전송() {
  sendKakao_('부동산 고객관리 카톡 연결 테스트입니다.\n이 메시지가 보이면 연결 성공입니다.', briefUrl_());
  Logger.log('보냈습니다. 카카오톡 나와의 채팅을 확인하세요.');
}

// [3단계] 매일 자동 전송 켜기
function step3_매일전송켜기() {
  ScriptApp.getProjectTriggers()
    .filter(function (t) { return t.getHandlerFunction() === 'dailyBrief'; })
    .forEach(function (t) { ScriptApp.deleteTrigger(t); });
  ScriptApp.newTrigger('dailyBrief')
    .timeBased().everyDays(1).atHour(SEND_HOUR).nearMinute(0).inTimezone(TZ)
    .create();
  Logger.log('매일 ' + SEND_HOUR + '시대에 브리핑을 보냅니다.');
}

// 매일 실행되는 함수: '브리핑' 탭의 오늘 브리핑을 보냅니다.
function dailyBrief() {
  const sh = SpreadsheetApp.getActiveSpreadsheet().getSheetByName(BRIEF_SHEET);
  const today = Utilities.formatDate(new Date(), TZ, 'yyyy-MM-dd');
  let d = sh.getRange('B1').getValue();
  if (d instanceof Date) d = Utilities.formatDate(d, TZ, 'yyyy-MM-dd');
  d = String(d).trim();

  let text;
  if (d === today) {
    text = String(sh.getRange('B2').getValue());
  } else {
    text = '오늘 브리핑이 아직 만들어지지 않았어요.\n'
      + '녹음 업로드(Autosync)나 자동 정리 작업을 확인해 주세요.\n'
      + '마지막 브리핑: ' + (d || '없음');
  }
  const warn = refreshExpiryWarning_();
  if (warn) text = warn + '\n' + text;
  sendKakao_(text, briefUrl_());
}

// ----- 내부 함수 -----
function briefUrl_() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const sh = ss.getSheetByName(BRIEF_SHEET);
  return ss.getUrl() + '#gid=' + sh.getSheetId();
}

function saveTokens_(j) {
  const now = Date.now();
  const p = props_();
  p.setProperty('ACCESS_TOKEN', j.access_token);
  p.setProperty('ACCESS_EXPIRES_AT', String(now + (j.expires_in - 300) * 1000));
  if (j.refresh_token) {
    p.setProperty('REFRESH_TOKEN', j.refresh_token);
    if (j.refresh_token_expires_in) {
      p.setProperty('REFRESH_EXPIRES_AT', String(now + j.refresh_token_expires_in * 1000));
    }
  }
}

function accessToken_() {
  const p = props_();
  const exp = Number(p.getProperty('ACCESS_EXPIRES_AT') || 0);
  if (p.getProperty('ACCESS_TOKEN') && Date.now() < exp) {
    return p.getProperty('ACCESS_TOKEN');
  }
  const refresh = p.getProperty('REFRESH_TOKEN');
  if (!refresh) throw new Error('카카오 연결이 없습니다. step1부터 다시 진행하세요.');
  const payload = { grant_type: 'refresh_token', client_id: KAKAO_REST_KEY, refresh_token: refresh };
  if (KAKAO_CLIENT_SECRET) payload.client_secret = KAKAO_CLIENT_SECRET;
  const res = UrlFetchApp.fetch('https://kauth.kakao.com/oauth/token', {
    method: 'post', payload: payload, muteHttpExceptions: true
  });
  const j = JSON.parse(res.getContentText());
  if (!j.access_token) {
    throw new Error('카카오 토큰 갱신 실패(다시 로그인 필요): ' + res.getContentText());
  }
  saveTokens_(j);
  return j.access_token;
}

function refreshExpiryWarning_() {
  const exp = Number(props_().getProperty('REFRESH_EXPIRES_AT') || 0);
  if (!exp) return '';
  const days = Math.floor((exp - Date.now()) / 86400000);
  if (days <= 7) {
    return '[알림] 카카오 연결이 ' + Math.max(days, 0) + '일 뒤 만료돼요. Apps Script에서 step1을 다시 실행해 주세요.';
  }
  return '';
}

function sendKakao_(text, linkUrl) {
  let t = String(text);
  if (t.length > 200) t = t.slice(0, 196) + ' …';
  const template = {
    object_type: 'text',
    text: t,
    link: { web_url: linkUrl, mobile_web_url: linkUrl },
    button_title: '전체 브리핑 보기'
  };
  const res = UrlFetchApp.fetch('https://kapi.kakao.com/v2/api/talk/memo/default/send', {
    method: 'post',
    headers: { Authorization: 'Bearer ' + accessToken_() },
    payload: { template_object: JSON.stringify(template) },
    muteHttpExceptions: true
  });
  if (res.getResponseCode() !== 200) {
    throw new Error('카톡 전송 실패: ' + res.getContentText());
  }
}

function page_(title, body) {
  return HtmlService.createHtmlOutput(
    '<div style="font-family:sans-serif;padding:24px"><h2>' + title + '</h2><p>' + body + '</p></div>');
}
