@echo off
cd /d "%~dp0"
title FewDSR Synchronized Audio and Waveform Visualizer
echo ========================================================
echo   FewDSR: Live Waveform & Synchronized Token Demo
echo   Rishita Bhandari (230000101080) & Radhika Negi (230000101076)
echo   UTU Dehradun - B.Tech CSE Mid-Term Review (40%% Milestone)
echo ========================================================
echo.
echo Launching Simplified Live Waveform Visualizer on http://localhost:8501 ...
echo (Runs 100%% offline on local CPU - no API keys or cloud tokens required)
echo.
python -m streamlit run simplified_demo.py --server.headless=false --browser.gatherUsageStats=false
pause
