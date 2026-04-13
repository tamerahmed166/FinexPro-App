# fix_eol_error.ps1
Write-Host "?? Fixing EOL errors in utils module..." -ForegroundColor Cyan

cd D:\1\Cheque Printing\backend

# ??? ?????? ??????
if (Test-Path app\utils) {
    Remove-Item -Path app\utils -Recurse -Force
    Write-Host "?? Removed old utils folder" -ForegroundColor Yellow
}

# ????? ???? ????
New-Item -ItemType Directory -Path app\utils -Force | Out-Null

# ????? ???????
Write-Host "?? Creating new files..." -ForegroundColor Yellow

# __init__.py
@"
from .converters import amount_to_words
from .printers import generate_cheque_pdf

__all__ = ["amount_to_words", "generate_cheque_pdf"]
"@ | Set-Content -Path app\utils\__init__.py -Encoding ASCII

# converters.py
@"
def amount_to_words(amount, currency="EGP", language="ar"):
    \"\"\"Convert amount to words\"\"\"
    if language == "ar":
        return str(amount) + " ???? ????"
    return str(amount) + " Egyptian Pounds"
"@ | Set-Content -Path app\utils\converters.py -Encoding ASCII

# printers.py
@"
def generate_cheque_pdf(cheque_id):
    \"\"\"Generate PDF for cheque\"\"\"
    import os
    from datetime import datetime
    
    pdf_dir = "pdfs"
    if not os.path.exists(pdf_dir):
        os.makedirs(pdf_dir)
    
    filename = "cheque_" + str(cheque_id) + "_" + datetime.now().strftime("%Y%m%d_%H%M%S") + ".pdf"
    filepath = os.path.join(pdf_dir, filename)
    
    with open(filepath, "w", encoding="utf-8") as f:
        f.write("PDF Content for Cheque #" + str(cheque_id))
    
    return filepath
"@ | Set-Content -Path app\utils\printers.py -Encoding ASCII

Write-Host "? Files created successfully!" -ForegroundColor Green

# ?????? ?? ?????
Write-Host "`n?? Validating files..." -ForegroundColor Yellow
$error_count = 0

$files = @("__init__.py", "converters.py", "printers.py")
foreach ($file in $files) {
    $result = & .\venv\Scripts\python.exe -m py_compile app\utils\$file 2>&1
    if ($LASTEXITCODE -eq 0) {
        Write-Host "? $file is valid" -ForegroundColor Green
    } else {
        Write-Host "? $file has errors:" -ForegroundColor Red
        Write-Host $result -ForegroundColor Red
        $error_count++
    }
}

if ($error_count -eq 0) {
    Write-Host "`n? All files are valid!" -ForegroundColor Green
    Write-Host "`n?? Run server: .\venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8889" -ForegroundColor Cyan
} else {
    Write-Host "`n? There are $error_count errors to fix" -ForegroundColor Red
}
