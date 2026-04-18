/**
 * حفظ دائم لرمز المؤسسة (company_code) على هذا الجهاز فقط، مرتبطاً باسم المستخدم.
 * يُستخدم تلقائياً عند تسجيل الدخول دون طباعته في كل مرة.
 */
const STORAGE_KEY = 'finexpro_company_codes_v1'

function _normalizeUsername(raw) {
  if (raw == null) return ''
  return String(raw).trim().toLowerCase()
}

function _readMap() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY)
    if (!raw) return {}
    const o = JSON.parse(raw)
    return o && typeof o === 'object' ? o : {}
  } catch {
    return {}
  }
}

function _writeMap(map) {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(map))
  } catch {
    /* وضع التصفح الخاص أو امتلاء التخزين */
  }
}

export function getStoredCompanyCode(username) {
  const u = _normalizeUsername(username)
  if (!u) return ''
  const code = _readMap()[u]
  return code != null ? String(code).trim() : ''
}

/** يحفظ الرمز بشكل دائم حتى بعد تسجيل الخروج (نفس الجهاز / نفس المتصفح). */
export function setStoredCompanyCode(username, companyCode) {
  const u = _normalizeUsername(username)
  const c = companyCode != null ? String(companyCode).trim().toUpperCase() : ''
  if (!u || !c) return
  const map = _readMap()
  map[u] = c
  _writeMap(map)
}

/** يستدعى بعد تسجيل دخول ناجح إن وُجد رمز شركة (ليس مدير منصة). */
export function rememberCompanyCodeAfterLogin(usernameUsed, user) {
  if (!user || Number(user.is_platform_admin) === 1) return
  const code = user.company_code
  if (code == null || String(code).trim() === '') return
  setStoredCompanyCode(usernameUsed, code)
}

export function clearStoredCompanyCode(username) {
  const u = _normalizeUsername(username)
  if (!u) return
  const map = _readMap()
  if (map[u] == null) return
  delete map[u]
  _writeMap(map)
}
