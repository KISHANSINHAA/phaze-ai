import sys
import os

# Add root directory to python path
sys.path.insert(0, os.path.dirname(__file__))

# Run Streamlit frontend application
import frontend.app
