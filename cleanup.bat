@echo off
REM Cleanup script - removes unnecessary files from the project

echo ========================================
echo Cleaning up project directory
echo ========================================
echo.

REM Remove test files
if exist "test_api.py" (
    echo Removing test_api.py...
    del "test_api.py"
)

if exist "test_imports.py" (
    echo Removing test_imports.py...
    del "test_imports.py"
)

if exist "test_pytorch.py" (
    echo Removing test_pytorch.py...
    del "test_pytorch.py"
)

if exist "example_client.py" (
    echo Removing example_client.py...
    del "example_client.py"
)

REM Remove extra documentation
if exist "HOW_TO_RUN.md" (
    echo Removing HOW_TO_RUN.md...
    del "HOW_TO_RUN.md"
)

if exist "QUICKSTART.md" (
    echo Removing QUICKSTART.md...
    del "QUICKSTART.md"
)

REM Remove training files (optional - comment out if you want to keep them)
REM if exist "plan_data_sentence_transformers.ipynb" (
REM     echo Removing plan_data_sentence_transformers.ipynb...
REM     del "plan_data_sentence_transformers.ipynb"
REM )

REM if exist "Iris Plan_Mapping Data_Top 100.xlsx" (
REM     echo Removing Iris Plan_Mapping Data_Top 100.xlsx...
REM     del "Iris Plan_Mapping Data_Top 100.xlsx"
REM )

REM Remove cache directories
if exist "__pycache__" (
    echo Removing __pycache__...
    rmdir /s /q "__pycache__"
)

if exist ".ipynb_checkpoints" (
    echo Removing .ipynb_checkpoints...
    rmdir /s /q ".ipynb_checkpoints"
)

echo.
echo ========================================
echo Cleanup complete!
echo ========================================
echo.
echo Remaining files:
echo - main.py (API application)
echo - start_api.bat (startup script)
echo - README.md (documentation)
echo - requirements.txt (dependencies)
echo - *.joblib files (trained models)
echo - venv/ (virtual environment)
echo.
pause
