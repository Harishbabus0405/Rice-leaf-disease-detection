# Rice Leaf Disease Detection

Quick start for running and evaluating the project from this root folder.

## Run the web app
1. Make sure dependencies are installed (system Python 3.13 is fine):
   ```powershell
   C:\Python313\python.exe -m pip install -r "Rice leaf disease detection\rice_disease_detector\requirements.txt"
   ```
2. Start the app:
   ```powershell
   python run.py
   ```
3. Open the browser at http://localhost:5000 and upload a leaf image.

## Evaluate the trained model
- Generate confusion matrix and metrics (uses all dataset images):
  ```powershell
  C:\Python313\python.exe gen_confusion_matrix.py
  ```
- Outputs:
  - `confusion_matrix.png` (full set)
  - `confusion_matrix_kfold.png` (5-fold summary)
  - Console shows accuracy and per-class metrics.

## Key files here
- `run.py` / `run_app.bat`: launch the Flask app from the correct path.
- `gen_confusion_matrix.py`: evaluation and confusion matrices.
- `check_model.py`: quick model/scaler info.
- `Rice leaf disease detection/rice_disease_detector/`: main app, model, and training code.

## Dataset
**Note:** The dataset is not included in this repository due to its size (~200MB).

The dataset was collected from Kaggle and should be placed under `Rice leaf disease detection/Rice Leaf Disease Images/` with the following class folders:
- `Bacterialblight`
- `Blast`
- `Brownspot`
- `Tungro`

You can download similar rice leaf disease datasets from Kaggle.

## Troubleshooting
- If you see module errors inside a venv, either activate the venv and reinstall requirements, or run with the system Python shown above.
- If the server says the file is missing, run commands from this root folder (where this README sits).
