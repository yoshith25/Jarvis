@echo off
echo Setting up Jarvis - Personal AI Assistant
echo.

echo Installing Python dependencies...
cd backend
pip install -r ../requirements.txt
if %errorlevel% neq 0 (
    echo Failed to install Python dependencies
    pause
    exit /b %errorlevel%
)

echo.
echo Installing Node.js dependencies...
cd ../frontend
if exist node_modules (
    echo Node modules already exist, skipping installation
) else (
    npm install
    if %errorlevel% neq 0 (
        echo Failed to install Node.js dependencies
        pause
        exit /b %errorlevel%
    )
)

echo.
echo Setup complete!
echo.
echo To start the backend server:
echo   cd backend & python main.py
echo.
echo To start the frontend server:
echo   cd frontend & npm run dev
echo.
echo Make sure Ollama is running with a model (e.g., 'ollama run mistral')
echo.

pause