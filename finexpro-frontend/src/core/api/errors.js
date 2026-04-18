/**
 * استخراج رسالة خطأ مقروءة من استجابة FastAPI / Axios.
 */
export function formatApiError(error) {
  const d = error?.response?.data?.detail
  if (d == null) {
    if (error?.code === 'ERR_NETWORK') return 'تعذّر الاتصال بالخادم. تحقق من الشبكة أو من تشغيل الـ API.'
    return error?.message || 'حدث خطأ غير متوقع'
  }
  if (typeof d === 'string') return d
  if (Array.isArray(d)) {
    return d
      .map((x) => (x && typeof x === 'object' && x.msg ? x.msg : JSON.stringify(x)))
      .filter(Boolean)
      .join('\n')
  }
  if (typeof d === 'object' && d.detail) return String(d.detail)
  return String(d)
}
