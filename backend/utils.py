import base64
import os
from io import BytesIO
from pathlib import Path

from num2words import num2words
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader

def convert_to_words(amount, lang='ar'):
    try:
        integer_part = int(amount)
        decimal_part = int(round((amount - integer_part) * 100))
        
        if lang == 'ar':
            words = num2words(integer_part, lang='ar')
            suffix = " جنيه مصري"
            if decimal_part > 0:
                decimal_words = num2words(decimal_part, lang='ar')
                words += f" و {decimal_words} قرشاً"
            return f"فقط وقدره {words}{suffix} لا غير"
        else:
            words = num2words(integer_part, lang='en').title()
            suffix = " Egyptian Pounds"
            if decimal_part > 0:
                decimal_words = num2words(decimal_part, lang='en')
                words += f" and {decimal_words} Cents"
            return f"Only {words}{suffix}"
    except Exception as e:
        return str(e)


_cheque_ar_font = None
_cheque_ar_font_bold = None


def _arabic_font_paths():
    windir = os.environ.get("WINDIR", r"C:\Windows")
    return [
        os.path.join(windir, "Fonts", "arialuni.ttf"),
        os.path.join(windir, "Fonts", "arial.ttf"),
        "/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]


def _arabic_bold_font_paths():
    windir = os.environ.get("WINDIR", r"C:\Windows")
    return [
        os.path.join(windir, "Fonts", "arialbd.ttf"),
        os.path.join(windir, "Fonts", "arialuni.ttf"),
        os.path.join(windir, "Fonts", "arial.ttf"),
    ]


def _arabic_capable_font():
    """Helvetica لا يعرض الحروف العربية؛ نستخدم TTF عند توفره على النظام."""
    global _cheque_ar_font
    if _cheque_ar_font is not None:
        return _cheque_ar_font
    if "ChequeArabic" in pdfmetrics.getRegisteredFontNames():
        _cheque_ar_font = "ChequeArabic"
        return _cheque_ar_font
    for p in _arabic_font_paths():
        if p and os.path.isfile(p):
            try:
                pdfmetrics.registerFont(TTFont("ChequeArabic", p))
                _cheque_ar_font = "ChequeArabic"
                return _cheque_ar_font
            except Exception:
                continue
    _cheque_ar_font = "Helvetica-Bold"
    return _cheque_ar_font


def _arabic_bold_font():
    """خط عربي أوضح للمستفيد والمبلغ بالتفقيط."""
    global _cheque_ar_font_bold
    if _cheque_ar_font_bold is not None:
        return _cheque_ar_font_bold
    if "ChequeArabicBold" in pdfmetrics.getRegisteredFontNames():
        _cheque_ar_font_bold = "ChequeArabicBold"
        return _cheque_ar_font_bold
    for p in _arabic_bold_font_paths():
        if p and os.path.isfile(p):
            try:
                pdfmetrics.registerFont(TTFont("ChequeArabicBold", p))
                _cheque_ar_font_bold = "ChequeArabicBold"
                return _cheque_ar_font_bold
            except Exception:
                continue
    return _arabic_capable_font()


def _arabic_pdf_text(s):
    """
    ReportLab يرسم النص من اليسار دون RTL؛ بدون إعادة تشكيل يظهر العربي معكوساً.
    """
    if s is None:
        return ""
    t = str(s)
    if not t.strip():
        return t
    try:
        import arabic_reshaper
        from bidi.algorithm import get_display

        reshaper = arabic_reshaper.ArabicReshaper()
        return get_display(reshaper.reshape(t))
    except Exception:
        return t


def _background_image_bytes(template):
    raw = template.get("background_image")
    if not raw:
        return None
    s = str(raw).strip()
    if not s:
        return None
    if s.startswith("data:"):
        comma = s.find(",")
        if comma != -1:
            try:
                return base64.b64decode(s[comma + 1 :])
            except Exception:
                return None
    p = Path(s)
    if p.is_file():
        return p.read_bytes()
    p2 = Path(__file__).resolve().parent / s
    if p2.is_file():
        return p2.read_bytes()
    return None


# نفس نظام الواجهة: date_x و cheque_width وحدات منطقية (مثل 800×356)، وليست مم.
# نحوّل إلى صفحة مطبوعة بحجم شيك تقريبي (عرض ~175 مم) مع الحفاظ على نسبة القالب.
PT_PER_MM = 2.83465
CHEQUE_PHYSICAL_WIDTH_MM = 175.0


def _logical_page_dimensions(template):
    W = float(template.get("width") or 800)
    H = float(template.get("height") or 356)
    if W <= 0:
        W = 800.0
    if H <= 0:
        H = 356.0
    height_mm = CHEQUE_PHYSICAL_WIDTH_MM * (H / W)
    page_w_pt = CHEQUE_PHYSICAL_WIDTH_MM * PT_PER_MM
    page_h_pt = height_mm * PT_PER_MM
    return W, H, page_w_pt, page_h_pt


def _x_pt(W, page_w_pt, x_logical, ox_mm):
    ox_pt = float(ox_mm or 0) * PT_PER_MM
    return (float(x_logical) / W) * page_w_pt + ox_pt


def _baseline_y_from_top(H, page_h_pt, y_logical, font_size_pt, oy_mm):
    """y_logical من أعلى القالب (مثل CSS top). ReportLab يستخدم خط الأساس من الأسفل."""
    oy_pt = float(oy_mm or 0) * PT_PER_MM
    y_top_from_bottom = (H - float(y_logical)) / H * page_h_pt
    # تقريب ارتفاع الحرف لمحاذاة خط الأساس مع موضع «top» في الواجهة
    ascent = float(font_size_pt) * 0.78
    return y_top_from_bottom - ascent + oy_pt


def _font_sizes_for_page(page_h_pt):
    """أحجام متناسبة مع ارتفاع الصفحة (مقروءة على شيك حقيقي)."""
    base = max(10.0, min(18.0, page_h_pt * 0.056))
    return {
        "date": base * 0.95,
        "payee": base * 1.12,
        "amount": base * 1.1,
        "amount_text": base * 1.05,
    }


def _draw_cheque_page(c, cheque_data, template):
    """رسم شيك واحد: الإحداثيات بنفس منطق الواجهة (نسب من عرض/ارتفاع القالب المنطقي)."""
    W, H, page_w_pt, page_h_pt = _logical_page_dimensions(template)

    img_bytes = _background_image_bytes(template)
    if img_bytes:
        try:
            bio = BytesIO(img_bytes)
            ir = ImageReader(bio)
            c.drawImage(ir, 0, 0, width=page_w_pt, height=page_h_pt, preserveAspectRatio=False, mask="auto")
        except Exception:
            pass

    ox = float(template.get("offset_x") or 0)
    oy = float(template.get("offset_y") or 0)

    ar_font = _arabic_capable_font()
    ar_bold = _arabic_bold_font()
    fs = _font_sizes_for_page(page_h_pt)

    c.setFont("Helvetica-Bold", fs["date"])
    c.drawString(
        _x_pt(W, page_w_pt, template["date_x"], ox),
        _baseline_y_from_top(H, page_h_pt, template["date_y"], fs["date"], oy),
        cheque_data["date"],
    )

    c.setFont(ar_bold, fs["payee"])
    c.drawString(
        _x_pt(W, page_w_pt, template["payee_x"], ox),
        _baseline_y_from_top(H, page_h_pt, template["payee_y"], fs["payee"], oy),
        _arabic_pdf_text(cheque_data["payee"]),
    )

    c.setFont("Helvetica-Bold", fs["amount"])
    c.drawString(
        _x_pt(W, page_w_pt, template["amount_x"], ox),
        _baseline_y_from_top(H, page_h_pt, template["amount_y"], fs["amount"], oy),
        f"#{cheque_data['amount']}#",
    )

    amt_lang = str(cheque_data.get("amount_text_lang") or "ar").lower()
    amt_body = cheque_data.get("amount_text") or ""
    if amt_lang == "en":
        c.setFont("Helvetica-Bold", fs["amount_text"])
        c.drawString(
            _x_pt(W, page_w_pt, template["amount_text_x"], ox),
            _baseline_y_from_top(H, page_h_pt, template["amount_text_y"], fs["amount_text"], oy),
            amt_body,
        )
    else:
        c.setFont(ar_bold, fs["amount_text"])
        c.drawString(
            _x_pt(W, page_w_pt, template["amount_text_x"], ox),
            _baseline_y_from_top(H, page_h_pt, template["amount_text_y"], fs["amount_text"], oy),
            _arabic_pdf_text(amt_body),
        )


def generate_cheque_pdf(cheque_data, template):
    buffer = BytesIO()
    _, _, width, height = _logical_page_dimensions(template)

    c = canvas.Canvas(buffer, pagesize=(width, height))
    _draw_cheque_page(c, cheque_data, template)
    c.showPage()
    c.save()

    buffer.seek(0)
    return buffer


def generate_bulk_cheque_pdf(rows, template):
    """Multiple cheques in one PDF; same template for each page."""
    buffer = BytesIO()
    _, _, width, height = _logical_page_dimensions(template)

    c = canvas.Canvas(buffer, pagesize=(width, height))
    for i, cheque_data in enumerate(rows):
        _draw_cheque_page(c, cheque_data, template)
        if i < len(rows) - 1:
            c.showPage()

    c.save()
    buffer.seek(0)
    return buffer
