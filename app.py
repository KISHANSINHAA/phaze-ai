import os
import sys
import runpy

# Add root directory to python path
root_dir = os.path.dirname(os.path.abspath(__file__))
if root_dir not in sys.path:
    sys.path.insert(0, root_dir)

# Execute frontend/app.py cleanly on every Streamlit rerun
frontend_app_path = os.path.join(root_dir, "frontend", "app.py")
runpy.run_path(frontend_app_path, run_name="__main__")
