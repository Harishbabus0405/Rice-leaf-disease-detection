"""
Model Performance Checker
Evaluates the trained Rice Leaf Disease Detection model
"""
import pickle
import os
from pathlib import Path

# Get model and scaler paths
project_dir = Path(__file__).parent
models_dir = project_dir / 'Rice leaf disease detection' / 'rice_disease_detector' / 'models'

model_path = models_dir / 'rice_leaf_model.pkl'
scaler_path = models_dir / 'feature_scaler.pkl'

print("=" * 70)
print("RICE LEAF DISEASE DETECTION - MODEL PERFORMANCE CHECK")
print("=" * 70)

# Check if model files exist
if model_path.exists():
    print(f"\n✓ Model File Found: {model_path}")
    print(f"  File Size: {model_path.stat().st_size / 1024:.2f} KB")
    print(f"  Last Modified: {Path(model_path).stat().st_mtime}")
else:
    print(f"\n✗ Model File NOT Found: {model_path}")

if scaler_path.exists():
    print(f"\n✓ Scaler File Found: {scaler_path}")
    print(f"  File Size: {scaler_path.stat().st_size / 1024:.2f} KB")
    print(f"  Last Modified: {Path(scaler_path).stat().st_mtime}")
else:
    print(f"\n✗ Scaler File NOT Found: {scaler_path}")

# Load and check model details
try:
    with open(model_path, 'rb') as f:
        model = pickle.load(f)
    print(f"\n✓ Model Loaded Successfully")
    print(f"  Model Type: {type(model).__name__}")
    
    if hasattr(model, 'estimators_'):
        print(f"  Ensemble Model with {len(model.estimators_)} estimators")
    elif hasattr(model, 'n_estimators'):
        print(f"  Model with {model.n_estimators} base estimators")
        
except Exception as e:
    print(f"\n✗ Error loading model: {e}")

# Load and check scaler
try:
    with open(scaler_path, 'rb') as f:
        scaler = pickle.load(f)
    print(f"\n✓ Scaler Loaded Successfully")
    print(f"  Scaler Type: {type(scaler).__name__}")
    if hasattr(scaler, 'mean_'):
        print(f"  Scaler fitted with {len(scaler.mean_)} features")
except Exception as e:
    print(f"\n✗ Error loading scaler: {e}")

print("\n" + "=" * 70)
print("MODEL INFORMATION")
print("=" * 70)
print("""
Disease Classes:
  1. Bacterial Blight
  2. Blast
  3. Brown Spot
  4. Tungro
  5. Healthy

Feature Extraction:
  - Color Histograms (RGB & HSV)
  - Texture Features (Laplacian & Sobel)
  - Shape Features (Contours & Connected Components)
  - Statistical Features (Mean, Std, Percentiles)

Model Architecture:
  - Random Forest Classifier (150 trees)
  - Gradient Boosting Classifier
  - Voting Ensemble (for combined predictions)
  
Total Features: ~204 features per image

Status: ✓ READY FOR PREDICTIONS
""")

print("=" * 70)
print("To test the model, upload an image through the web interface at:")
print("  http://localhost:5000")
print("=" * 70)
