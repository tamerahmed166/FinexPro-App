"""
download_fonts.py
=================
يُحمّل خطوط Noto Arabic من Google Fonts ويضعها في مجلد fonts/
الاستخدام:
    python3 download_fonts.py
"""
import os
import urllib.request

FONTS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts")
os.makedirs(FONTS_DIR, exist_ok=True)

FONTS = [
    (
        "NotoSansArabic-Regular.ttf",
        "https://github.com/googlefonts/noto-fonts/raw/main/hinted/ttf/NotoSansArabic/NotoSansArabic-Regular.ttf",
    ),
    (
        "NotoSansArabic-Bold.ttf",
        "https://github.com/googlefonts/noto-fonts/raw/main/hinted/ttf/NotoSansArabic/NotoSansArabic-Bold.ttf",
    ),
]


def download(name, url):
    dest = os.path.join(FONTS_DIR, name)
    if os.path.isfile(dest):
        print(f"  ✓ موجود مسبقاً: {name}")
        return
    print(f"  ⬇ تحميل {name} ...")
    try:
        urllib.request.urlretrieve(url, dest)
        size = os.path.getsize(dest) // 1024
        print(f"  ✓ {name}  ({size} KB)")
    except Exception as e:
        print(f"  ✗ فشل تحميل {name}: {e}")


print("\n[fonts] تحميل خطوط Noto Arabic ...")
for font_name, font_url in FONTS:
    download(font_name, font_url)

print(f"\n[fonts] المجلد: {FONTS_DIR}")
print("[fonts] أعد تشغيل main.py لتفعيل الخطوط\n")
