"""
Confusion Matrix for Rice Leaf Disease Detection Model
Uses the exact same feature extraction as the training script
"""
import os
import numpy as np
import pickle
from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.metrics import confusion_matrix, classification_report, accuracy_score
from scipy import ndimage
import cv2
import warnings

warnings.filterwarnings('ignore')

try:
    import matplotlib.pyplot as plt
    import seaborn as sns
    MATPLOTLIB_AVAILABLE = True
except ImportError:
    MATPLOTLIB_AVAILABLE = False

DISEASE_CLASSES = ['Bacterialblight', 'Blast', 'Brownspot', 'Tungro', 'Healthy']
IMG_SIZE = 224
# Set to None to use all images; was 150 previously for speed
MAX_SAMPLES_PER_CLASS = None
K_FOLDS = 5  # for optional stratified cross-validation

# Paths
project_dir = Path(__file__).parent
rice_detector_dir = project_dir / 'Rice leaf disease detection' / 'rice_disease_detector'
models_dir = rice_detector_dir / 'models'
dataset_dir = project_dir / 'Rice leaf disease detection' / 'Rice Leaf Disease Images'

MODEL_PATH = models_dir / 'rice_leaf_model.pkl'
SCALER_PATH = models_dir / 'feature_scaler.pkl'

print("=" * 80)
print("CONFUSION MATRIX GENERATOR")
print("=" * 80)

# Load model and scaler
print("\n[1/4] Loading model and scaler...")
with open(MODEL_PATH, 'rb') as f:
    model = pickle.load(f)
print(f"✓ Model loaded")

with open(SCALER_PATH, 'rb') as f:
    scaler = pickle.load(f)
print(f"✓ Scaler loaded (expects {scaler.n_features_in_} features)")

# Feature extraction (matching training script)
def extract_all_features(img_array):
    """Extract features matching the training script"""
    features = []
    
    # Color features (3 channels * 16 bins = 48)
    for channel in range(3):
        hist = np.histogram(img_array[:, :, channel], bins=16)[0]
        features.extend(hist)
    
    # Texture features (8)
    gray = np.mean(img_array, axis=2)
    laplacian = ndimage.laplace(gray)
    features.extend([
        np.mean(laplacian), np.std(laplacian),
        np.percentile(laplacian, 25), np.percentile(laplacian, 75)
    ])
    
    sobel_x = ndimage.sobel(gray, axis=0)
    sobel_y = ndimage.sobel(gray, axis=1)
    sobel_mag = np.sqrt(sobel_x**2 + sobel_y**2)
    features.extend([
        np.mean(sobel_mag), np.std(sobel_mag),
        np.percentile(sobel_mag, 25), np.percentile(sobel_mag, 75)
    ])
    
    # Shape features (4)
    binary = gray > np.mean(gray)
    labeled, num_feats = ndimage.label(binary)
    features.extend([
        num_feats,
        np.mean([ndimage.sum(binary, labeled, i) for i in range(1, min(num_feats + 1, 10))]) if num_feats > 0 else 0,
        np.std(binary),
        np.sum(binary) / (IMG_SIZE * IMG_SIZE)
    ])
    
    # HSV features (3 channels * 16 bins = 48)
    img_uint8 = (img_array * 255).astype(np.uint8)
    hsv = cv2.cvtColor(img_uint8, cv2.COLOR_RGB2HSV)
    for channel in range(3):
        hist = np.histogram(hsv[:, :, channel], bins=16)[0]
        features.extend(hist)
    
    # Edge features (3)
    img_uint8_gray = (gray * 255).astype(np.uint8)
    edges = cv2.Canny(img_uint8_gray, 50, 150)
    features.extend([
        np.sum(edges > 0) / (IMG_SIZE * IMG_SIZE),
        np.mean(edges),
        np.std(edges)
    ])
    
    # Spatial features (~432: 14x14x3)
    downsampled = img_array[::16, ::16, :]
    spatial_features = downsampled.flatten()
    features.extend(spatial_features)
    
    return np.array(features)

# Load dataset
print("\n[2/4] Loading sample dataset...")
images = []
labels = []
label_map = {cls: idx for idx, cls in enumerate(DISEASE_CLASSES)}

for disease_class in DISEASE_CLASSES:
    class_dir = dataset_dir / disease_class
    class_count = 0
    limit = MAX_SAMPLES_PER_CLASS if MAX_SAMPLES_PER_CLASS is not None else float('inf')
    if class_dir.exists():
        for img_file in class_dir.glob('*.*'):
            if class_count >= limit:
                break
            if img_file.suffix.lower() in ['.jpg', '.jpeg', '.png', '.bmp', '.gif']:
                try:
                    img = cv2.imread(str(img_file))
                    if img is not None:
                        img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
                        img = cv2.resize(img, (IMG_SIZE, IMG_SIZE))
                        img = img / 255.0
                        
                        features = extract_all_features(img)
                        images.append(features)
                        labels.append(label_map[disease_class])
                        class_count += 1
                        if MAX_SAMPLES_PER_CLASS:
                            print(f"  {disease_class}: {class_count}/{MAX_SAMPLES_PER_CLASS}", end='\r')
                        else:
                            if class_count % 200 == 0:
                                print(f"  {disease_class}: {class_count} loaded", end='\r')
                except:
                    pass

X = np.array(images)
y = np.array(labels)
print(f"\n✓ Loaded {len(images)} images ({len(images)//5} per class)")
print(f"✓ Features per image: {X.shape[1]}")

# Split data
print("\n[3/4] Preparing test set...")
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

# Scale
X_train_scaled = scaler.transform(X_train)
X_test_scaled = scaler.transform(X_test)
print(f"✓ Training: {len(X_train)} | Test: {len(X_test)}")

# Predict
print("\n[4/4] Generating predictions...")
y_pred = model.predict(X_test_scaled)
accuracy = accuracy_score(y_test, y_pred)
cm = confusion_matrix(y_test, y_pred, labels=range(len(DISEASE_CLASSES)))

# Results
print("\n" + "=" * 80)
print(f"OVERALL ACCURACY: {accuracy:.2%}")
print("=" * 80)

print("\nCONFUSION MATRIX\n")
print(f"{'':20s}", end='')
for cls in DISEASE_CLASSES:
    print(f"{cls[:12]:>12s}", end='')
print()

for i, true_cls in enumerate(DISEASE_CLASSES):
    print(f"{true_cls:20s}", end='')
    for j in range(len(DISEASE_CLASSES)):
        print(f"{cm[i, j]:>12d}", end='')
    print()

print("\nPER-CLASS ACCURACY\n")
for i, cls in enumerate(DISEASE_CLASSES):
    class_total = cm[i].sum()
    class_correct = cm[i, i]
    if class_total > 0:
        class_accuracy = class_correct / class_total
        print(f"  {cls:20s}: {class_accuracy:6.2%} ({class_correct:2d}/{class_total:2d})")

print("\n" + "=" * 80)
print("CLASSIFICATION REPORT\n")
unique_labels = np.unique(y_test)
filtered_names = [DISEASE_CLASSES[i] for i in unique_labels]
print(classification_report(y_test, y_pred, labels=unique_labels, target_names=filtered_names, zero_division=0))

# Visualization
if MATPLOTLIB_AVAILABLE:
    print("Saving confusion matrix visualization...")
    fig, ax = plt.subplots(figsize=(10, 8))
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', 
                xticklabels=DISEASE_CLASSES, yticklabels=DISEASE_CLASSES, ax=ax)
    ax.set_ylabel('True Label', fontsize=12, fontweight='bold')
    ax.set_xlabel('Predicted Label', fontsize=12, fontweight='bold')
    ax.set_title(f'Confusion Matrix - Accuracy: {accuracy:.2%}', fontsize=14, fontweight='bold')
    plt.xticks(rotation=45, ha='right')
    
    output_path = Path(__file__).parent / 'confusion_matrix.png'
    plt.tight_layout()
    plt.savefig(output_path, dpi=150)
    print(f"✓ Saved to: {output_path}\n")
    plt.close()

# Optional: K-Fold cross-validation on the loaded sample
if len(X) > 0 and len(np.unique(y)) > 1:
    from sklearn.model_selection import StratifiedKFold

    print("Running stratified k-fold evaluation (same loaded sample)...")
    skf = StratifiedKFold(n_splits=K_FOLDS, shuffle=True, random_state=42)
    fold_acc = []
    fold_cms = []

    for fold_idx, (train_idx, test_idx) in enumerate(skf.split(X, y), 1):
        X_train_fold = scaler.transform(X[train_idx])
        X_test_fold = scaler.transform(X[test_idx])
        y_train_fold, y_test_fold = y[train_idx], y[test_idx]

        y_pred_fold = model.predict(X_test_fold)
        acc_fold = accuracy_score(y_test_fold, y_pred_fold)
        cm_fold = confusion_matrix(y_test_fold, y_pred_fold, labels=range(len(DISEASE_CLASSES)))

        fold_acc.append(acc_fold)
        fold_cms.append(cm_fold)

        print(f"  Fold {fold_idx}: accuracy={acc_fold:.2%}")

    mean_acc = np.mean(fold_acc)
    std_acc = np.std(fold_acc)
    summed_cm = np.sum(fold_cms, axis=0)

    print("\n" + "=" * 80)
    print(f"K-FOLD MEAN ACCURACY: {mean_acc:.2%} (+/- {std_acc:.4f})")
    print("K-FOLD CONFUSION MATRIX (summed across folds)\n")

    print(f"{'':20s}", end='')
    for cls in DISEASE_CLASSES:
        print(f"{cls[:12]:>12s}", end='')
    print()

    for i, true_cls in enumerate(DISEASE_CLASSES):
        print(f"{true_cls:20s}", end='')
        for j in range(len(DISEASE_CLASSES)):
            print(f"{summed_cm[i, j]:>12d}", end='')
        print()

    if MATPLOTLIB_AVAILABLE:
        print("Saving k-fold confusion matrix visualization...")
        fig, ax = plt.subplots(figsize=(10, 8))
        sns.heatmap(summed_cm, annot=True, fmt='d', cmap='Greens',
                    xticklabels=DISEASE_CLASSES, yticklabels=DISEASE_CLASSES, ax=ax)
        ax.set_ylabel('True Label', fontsize=12, fontweight='bold')
        ax.set_xlabel('Predicted Label', fontsize=12, fontweight='bold')
        ax.set_title(f'K-Fold Confusion Matrix - Mean Acc: {mean_acc:.2%}', fontsize=14, fontweight='bold')
        plt.xticks(rotation=45, ha='right')
        output_path = Path(__file__).parent / 'confusion_matrix_kfold.png'
        plt.tight_layout()
        plt.savefig(output_path, dpi=150)
        print(f"✓ Saved to: {output_path}\n")
        plt.close()

print("✓ ANALYSIS COMPLETE")
print("=" * 80)
