# ANVAYA – Your Life. Your Health. Your Strength.

A mobile-first women's health and wellness companion built with Python Flask.

## Requirements
- Python 3.11 or newer
- VS Code (recommended)

## Windows setup (PowerShell)
1. Open this folder in VS Code.
2. Open Terminal → New Terminal.
3. Create a virtual environment:

   ```powershell
   python -m venv venv
   ```

4. Activate it:

   ```powershell
   .\venv\Scripts\Activate.ps1
   ```

   If PowerShell blocks activation, run this once in the current terminal:

   ```powershell
   Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
   .\venv\Scripts\Activate.ps1
   ```

5. Install packages:

   ```powershell
   python -m pip install -r requirements.txt
   ```

6. Start the website:

   ```powershell
   python app.py
   ```

7. Open **http://127.0.0.1:5000** in your browser.

## Current build
- Project foundation, shared Jinja2 base template and ANVAYA design system.
- Page 1: Welcome / splash screen.
- `/login` is a temporary placeholder for Page 2.

## Security note
The development secret key in `config.py` must be replaced with a long random environment secret before deployment. Do not deploy Flask debug mode publicly.
