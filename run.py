"""
Simple launcher for Rice Leaf Disease Detection App
Run this file from the root directory: python run.py
"""
import os
import sys
import subprocess

# Use system Python to avoid venv issues
SYSTEM_PYTHON = r'C:\Python313\python.exe'

# Get the correct directory
project_dir = os.path.join(os.path.dirname(__file__), 'Rice leaf disease detection', 'rice_disease_detector')
app_path = os.path.join(project_dir, 'app.py')

# Run the app
if __name__ == '__main__':
    os.chdir(project_dir)
    # Use system Python if available, otherwise use current Python
    python_exe = SYSTEM_PYTHON if os.path.exists(SYSTEM_PYTHON) else sys.executable
    subprocess.run([python_exe, 'app.py'])
