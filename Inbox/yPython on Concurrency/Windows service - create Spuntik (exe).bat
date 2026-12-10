@echo off
for /f "skip=1 delims={}, " %%A in ('wmic nicconfig get ipaddress') do for /f "tokens=1" %%B in ("%%~A") do set "IP=%%~B"
echo %IP%

rem notebook
if %IP% == 12.23.31.250 (
  set service = "...exe"
) else (echo mismatched to %IP%)

rem desktop
if %IP% == 12.23.30.45 (
  set service = "...exe"
) else (echo mismatched to %IP%)

if "%service%" == "" (
  echo service for %IP% is not found
) else (
  sc \\%IP% delete Columbia
  sc \\%IP% create Columbia binPath= %service%
  timeout 3
  sc \\%IP% start Columbia
)

echo done
timeout 5