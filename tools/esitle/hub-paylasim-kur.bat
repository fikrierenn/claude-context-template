@echo off
REM ============================================================
REM  esitle hub paylasimi kurar: C$ yonetim paylasimi yerine
REM  adanmis bir SMB paylasimi. EDR'nin "C$'ye kopyalama"
REM  davranis tespitini tetikleyen ortutuyu kaldirmak icin.
REM
REM  BU DOSYA HUB SUNUCUSUNDA (10.100.1.120) YONETICI OLARAK
REM  CALISTIRILIR. Cift tikla: UAC yukseltmesini kendisi ister.
REM ============================================================

setlocal

REM --- Ayarlar --------------------------------------------------
set "PAYLASIM=gitesitle"
set "YOL=C:\git"
set "KULLANICI=BKM\fikri.eren"
REM -------------------------------------------------------------

REM --- Yonetici degilse kendini yukselt ------------------------
net session >nul 2>&1
if %errorlevel% neq 0 (
    echo Yonetici yetkisi gerekiyor, yukseltiliyor...
    powershell -NoProfile -Command "Start-Process -FilePath '%~f0' -Verb RunAs"
    exit /b
)

echo.
echo === esitle hub paylasimi kuruluyor ===
echo Paylasim : %PAYLASIM%
echo Yol      : %YOL%
echo Kullanici: %KULLANICI%
echo.

REM --- Klasor var mi ------------------------------------------
if not exist "%YOL%\" (
    echo [HATA] Klasor yok: %YOL%
    echo Hub bare repolari burada olmali. Yol yanlissa yukaridaki YOL satirini duzelt.
    goto :son
)

REM --- Eski paylasim varsa kaldir -----------------------------
net share %PAYLASIM% >nul 2>&1
if %errorlevel% equ 0 (
    echo Var olan paylasim kaldiriliyor...
    net share %PAYLASIM% /delete /y
)

REM --- Paylasimi olustur (paylasim-duzeyi: kullaniciya CHANGE) -
echo Paylasim olusturuluyor...
net share %PAYLASIM%="%YOL%" /GRANT:"%KULLANICI%",CHANGE /REMARK:"esitle git hub (plan 58)"
if %errorlevel% neq 0 (
    echo [HATA] Paylasim olusturulamadi.
    goto :son
)

REM --- NTFS izni: kullaniciya yazma + alt klasorlere miras ----
echo NTFS izni veriliyor...
icacls "%YOL%" /grant "%KULLANICI%:(OI)(CI)M" /T /C >nul
if %errorlevel% neq 0 (
    echo [UYARI] icacls kismen basarisiz olabilir, yukaridaki satirlari kontrol et.
)

echo.
echo === BITTI ===
echo Yeni yol: \\10.100.1.120\%PAYLASIM%
echo.
echo Sonraki adim (makinelerde, BEN yapacagim):
echo   esitle.json icinde hubRoot = //10.100.1.120/%PAYLASIM%
echo   safe.directory ve varsa eski C$ referanslari guncellenir.
echo.

:son
echo.
pause
endlocal
