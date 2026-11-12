@echo off
rem Run as Administrator. Copies the already-built pgvector 0.8.1 (x64) into PostgreSQL 17.
set "SRC=C:\Users\lionnel.rajaonarivon\AppData\Local\Temp\pgvector"
set "PG=C:\Program Files\PostgreSQL\17"

net session >nul 2>&1 || (echo ERROR: run this as Administrator & exit /b 1)
if not exist "%SRC%\vector.dll" (echo ERROR: %SRC%\vector.dll not found & exit /b 1)

copy /Y "%SRC%\vector.dll"      "%PG%\lib\"              || exit /b 1
copy /Y "%SRC%\vector.control"  "%PG%\share\extension\"  || exit /b 1
copy /Y "%SRC%\sql\vector--*.sql" "%PG%\share\extension\" || exit /b 1
echo.
echo pgvector files installed. Tell Claude, or run: CREATE EXTENSION vector;
