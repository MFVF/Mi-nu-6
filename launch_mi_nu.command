#!/bin/bash
# Lanzador de mi Nu (macOS/Linux)
cd "$(dirname "$0")"
pip install -r requirements.txt
streamlit run app.py
