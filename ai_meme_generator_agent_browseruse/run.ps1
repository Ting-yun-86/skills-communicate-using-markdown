$ErrorActionPreference = "Stop"

Set-Location -Path $PSScriptRoot
python -m streamlit run app.py
