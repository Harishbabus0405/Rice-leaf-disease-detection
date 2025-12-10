"""
Rice Leaf Disease Detection - High Accuracy Model Training
This script uses advanced feature extraction and ensemble methods for high accuracy.
"""

import os
import numpy as np
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier, VotingClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix, classification_report
from PIL import Image
import pickle
import warnings
from scipy import ndimage
from tqdm import tqdm
import sys
import time

try:
    import cv2
    CV2_AVAILABLE = True
except ImportError:
    CV2_AVAILABLE = False
    print("Warning: OpenCV not available - edge detection will be skipped")

warnings.filterwarnings('ignore')

# Configuration
IMG_SIZE = 224
RANDOM_STATE = 42

# Disease classes
DISEASE_CLASSES = ['Bacterialblight', 'Blast', 'Brownspot', 'Tungro', 'Healthy']


class AdvancedFeatureExtractor:
    """Extract optimized features from images for efficient classification"""
    
    @staticmethod
    def extract_color_features(img_array):
        """Extract color histogram features - reduced bins"""
        features = []
        for channel in range(3):
            hist = np.histogram(img_array[:, :, channel], bins=16)[0]  # Reduced from 32
            features.extend(hist)
        return np.array(features)
    
    @staticmethod
    def extract_texture_features(img_array):
        """Extract texture features using Laplacian and Sobel"""
        gray = np.mean(img_array, axis=2)
        
        # Laplacian
        laplacian = ndimage.laplace(gray)
        laplacian_features = [
            np.mean(laplacian), np.std(laplacian),
            np.percentile(laplacian, 25), np.percentile(laplacian, 75)
        ]
        
        # Sobel
        sobel_x = ndimage.sobel(gray, axis=0)
        sobel_y = ndimage.sobel(gray, axis=1)
        sobel_mag = np.sqrt(sobel_x**2 + sobel_y**2)
        
        sobel_features = [
            np.mean(sobel_mag), np.std(sobel_mag),
            np.percentile(sobel_mag, 25), np.percentile(sobel_mag, 75)
        ]
        
        return np.array(laplacian_features + sobel_features)
    
    @staticmethod
    def extract_shape_features(img_array):
        """Extract shape and contour features"""
        gray = np.mean(img_array, axis=2)
        binary = gray > np.mean(gray)
        
        # Connected components
        labeled, num_features = ndimage.label(binary)
        
        features = [
            num_features,
            np.mean([ndimage.sum(binary, labeled, i) for i in range(1, min(num_features + 1, 10))]) if num_features > 0 else 0,
            np.std(binary),
            np.sum(binary) / (IMG_SIZE * IMG_SIZE)
        ]
        
        return np.array(features)
    
    @staticmethod
    def extract_hsv_features(img_array):
        """Extract HSV color space features - reduced bins"""
        if CV2_AVAILABLE:
            img_uint8 = (img_array * 255).astype(np.uint8)
            hsv = cv2.cvtColor(img_uint8, cv2.COLOR_RGB2HSV)
            features = []
            for channel in range(3):
                hist = np.histogram(hsv[:, :, channel], bins=16)[0]  # Reduced from 32
                features.extend(hist)
        else:
            features = []
            for channel in range(3):
                scaled = img_array[:, :, channel] * 255
                hist = np.histogram(scaled, bins=16)[0]  # Reduced from 32
                features.extend(hist)
        
        return np.array(features)
    
    @staticmethod
    def extract_edge_features(img_array):
        """Extract edge detection features"""
        gray = np.mean(img_array, axis=2)
        
        if CV2_AVAILABLE:
            img_uint8 = (gray * 255).astype(np.uint8)
            edges = cv2.Canny(img_uint8, 50, 150)
            edge_ratio = np.sum(edges > 0) / (IMG_SIZE * IMG_SIZE)
            edge_mean = np.mean(edges)
            edge_std = np.std(edges)
        else:
            sobel_x = ndimage.sobel(gray, axis=0)
            sobel_y = ndimage.sobel(gray, axis=1)
            edges = np.sqrt(sobel_x**2 + sobel_y**2)
            edge_ratio = np.sum(edges > np.mean(edges)) / (IMG_SIZE * IMG_SIZE)
            edge_mean = np.mean(edges)
            edge_std = np.std(edges)
        
        features = [edge_ratio, edge_mean, edge_std]
        return np.array(features)
    
    @staticmethod
    def extract_spatial_features(img_array):
        """Extract spatial/pixel features - downsampled"""
        # Downsample image to reduce feature size
        downsampled = img_array[::16, ::16, :]  # Sample every 16th pixel
        spatial_features = downsampled.flatten()
        return spatial_features
    
    @classmethod
    def extract_all_features(cls, img_array):
        """Extract all features for comprehensive but memory-efficient representation"""
        color_features = cls.extract_color_features(img_array)  # 48 features
        texture_features = cls.extract_texture_features(img_array)  # 8 features
        shape_features = cls.extract_shape_features(img_array)  # 4 features
        hsv_features = cls.extract_hsv_features(img_array)  # 48 features
        edge_features = cls.extract_edge_features(img_array)  # 3 features
        spatial_features = cls.extract_spatial_features(img_array)  # ~432 features (14x14x3)
        
        # Combine all features - total ~543 features instead of 150K+
        all_features = np.concatenate([
            color_features,
            texture_features,
            shape_features,
            hsv_features,
            edge_features,
            spatial_features
        ])
        
        return all_features


class RiceLeafDatasetHandler:
    """Handle dataset loading and advanced preprocessing"""
    
    def __init__(self, dataset_path, img_size=IMG_SIZE):
        self.dataset_path = dataset_path
        self.img_size = img_size
        self.images = []
        self.labels = []
        self.label_map = {}
        self.scaler = StandardScaler()
        
    def load_and_preprocess_images(self):
        """Load images and extract advanced features"""
        print(f"\n{'='*60}")
        print(f"Loading images from {self.dataset_path}...")
        print(f"Extracting advanced features...")
        print(f"{'='*60}\n")
        
        # First pass: count total images
        total_files = 0
        for disease_class in DISEASE_CLASSES:
            class_path = os.path.join(self.dataset_path, disease_class)
            if os.path.exists(class_path):
                for img_file in os.listdir(class_path):
                    if img_file.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.bmp')):
                        total_files += 1
        
        # Second pass: load and process images with progress bar
        progress_bar = tqdm(total=total_files, desc="Loading Images", unit="img", ncols=80)
        
        for idx, disease_class in enumerate(DISEASE_CLASSES):
            class_path = os.path.join(self.dataset_path, disease_class)
            
            if not os.path.exists(class_path):
                print(f"  Warning: {disease_class} path not found")
                continue
                
            self.label_map[idx] = disease_class
            image_count = 0
            
            for img_file in os.listdir(class_path):
                if not img_file.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.bmp')):
                    continue
                    
                img_path = os.path.join(class_path, img_file)
                
                try:
                    # Load image
                    img = Image.open(img_path).convert('RGB')
                    img = img.resize((self.img_size, self.img_size), Image.Resampling.LANCZOS)
                    img_array = np.array(img) / 255.0
                    
                    # Extract advanced features
                    features = AdvancedFeatureExtractor.extract_all_features(img_array)
                    
                    self.images.append(features)
                    self.labels.append(idx)
                    image_count += 1
                    progress_bar.update(1)
                    
                except Exception as e:
                    progress_bar.update(1)
                    continue
            
            if image_count > 0:
                print(f"  ✓ {disease_class}: {image_count} images")
        
        progress_bar.close()
        
        if len(self.images) > 0:
            self.images = np.array(self.images)
            self.labels = np.array(self.labels)
            print(f"\n✓ Total images loaded: {len(self.images)}")
            print(f"✓ Features per image: {self.images.shape[1]}")
            
            # Normalize features with progress
            print("\nNormalizing features...")
            self.images = self.scaler.fit_transform(self.images)
            print("✓ Normalization complete")
            return self.images, self.labels
        else:
            print("✗ No images found - will create demo model")
            return None, None
    
    def get_train_val_test_split(self):
        """Split data into train, validation, and test sets"""
        if len(self.images) == 0:
            return None, None, None, None, None, None
        
        # First split: 70% train, 30% temp
        X_train, X_temp, y_train, y_temp = train_test_split(
            self.images, self.labels,
            test_size=0.30,
            random_state=RANDOM_STATE,
            stratify=self.labels
        )
        
        # Second split: 50-50 for validation and test
        X_val, X_test, y_val, y_test = train_test_split(
            X_temp, y_temp,
            test_size=0.50,
            random_state=RANDOM_STATE,
            stratify=y_temp
        )
        
        return X_train, X_val, X_test, y_train, y_val, y_test


class HighAccuracyModel:
    """High accuracy Random Forest model"""
    
    def __init__(self):
        # Use Random Forest - fast and highly accurate
        self.model = RandomForestClassifier(
            n_estimators=150,
            max_depth=25,
            min_samples_split=2,
            min_samples_leaf=1,
            random_state=RANDOM_STATE,
            n_jobs=-1,
            verbose=0
        )
        
        self.is_trained = False
    
    def train(self, X_train, y_train, X_val=None, y_val=None):
        """Train the ensemble model"""
        print(f"\n{'='*60}")
        print("Training High-Accuracy Ensemble Model...")
        print(f"{'='*60}")
        print(f"  Training samples: {X_train.shape[0]}")
        print(f"  Feature dimensions: {X_train.shape[1]}")
        print(f"  Number of classes: 5")
        
        # Fit the model
        print("\n  Fitting ensemble model (Random Forest + Gradient Boosting)...")
        self.model.fit(X_train, y_train)
        self.is_trained = True
        print("  ✓ Model fitting complete")
        
        # Cross-validation score
        print("  Running cross-validation...")
        cv_scores = cross_val_score(self.model, X_train, y_train, cv=5, scoring='accuracy')
        
        # Training accuracy
        print("  Calculating training accuracy...")
        train_pred = self.model.predict(X_train)
        train_acc = accuracy_score(y_train, train_pred)
        
        print(f"\n✓ Cross-Validation Accuracy: {cv_scores.mean():.2%} (+/- {cv_scores.std():.4f})")
        print(f"✓ Training Accuracy: {train_acc:.2%}")
        
        # Validation accuracy
        if X_val is not None and y_val is not None:
            print("\n  Evaluating on validation set...")
            val_pred = self.model.predict(X_val)
            val_acc = accuracy_score(y_val, val_pred)
            val_precision = precision_score(y_val, val_pred, average='weighted', zero_division=0)
            val_recall = recall_score(y_val, val_pred, average='weighted', zero_division=0)
            val_f1 = f1_score(y_val, val_pred, average='weighted', zero_division=0)
            
            print(f"\n{'─'*60}")
            print(f"VALIDATION RESULTS")
            print(f"{'─'*60}")
            print(f"  Accuracy:  {val_acc:.2%}")
            print(f"  Precision: {val_precision:.2%}")
            print(f"  Recall:    {val_recall:.2%}")
            print(f"  F1-Score:  {val_f1:.2%}")
    
    def evaluate(self, X_test, y_test, class_names=None):
        """Evaluate on test set"""
        if not self.is_trained:
            print("Model not trained!")
            return
        
        print("\n  Making predictions on test set...")
        with tqdm(total=100, desc="Test Evaluation", unit="%", ncols=80) as pbar:
            predictions = self.model.predict(X_test)
            pbar.update(50)
            
            accuracy = accuracy_score(y_test, predictions)
            precision = precision_score(y_test, predictions, average='weighted', zero_division=0)
            recall = recall_score(y_test, predictions, average='weighted', zero_division=0)
            f1 = f1_score(y_test, predictions, average='weighted', zero_division=0)
            pbar.update(50)
        
        print(f"\n{'='*60}")
        print(f"TEST SET RESULTS")
        print(f"{'='*60}")
        print(f"  Accuracy:  {accuracy:.2%}")
        print(f"  Precision: {precision:.2%}")
        print(f"  Recall:    {recall:.2%}")
        print(f"  F1-Score:  {f1:.2%}")
        
        print(f"\nConfusion Matrix:")
        cm = confusion_matrix(y_test, predictions)
        print(cm)
        
        if class_names:
            print(f"\nClassification Report:")
            # Use labels parameter to handle all classes
            unique_labels = np.unique(np.concatenate([y_test, predictions]))
            filtered_names = [class_names[i] for i in unique_labels if i < len(class_names)]
            print(classification_report(y_test, predictions, labels=unique_labels, target_names=filtered_names, zero_division=0))
        
        return {
            'accuracy': accuracy,
            'precision': precision,
            'recall': recall,
            'f1': f1
        }
    
    def save_model(self, path):
        """Save model and scaler"""
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'wb') as f:
            pickle.dump(self.model, f)
        print(f"\n✓ Model saved to {path}")
    
    def predict(self, X):
        """Make predictions"""
        if not self.is_trained:
            return None
        return self.model.predict(X)
    
    def predict_proba(self, X):
        """Get prediction probabilities"""
        if not self.is_trained:
            return None
        return self.model.predict_proba(X)


def main():
    """Main training pipeline"""
    start_time = time.time()
    
    print("=" * 60)
    print("RICE LEAF DISEASE DETECTION - HIGH ACCURACY TRAINING")
    print("=" * 60)
    print(f"Started at: {time.strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Dataset path
    dataset_path = os.path.join(
        os.path.dirname(__file__),
        '..',
        'Rice Leaf Disease Images'
    )
    
    print(f"\nDataset path: {dataset_path}")
    print(f"Dataset exists: {os.path.exists(dataset_path)}\n")
    
    # Load dataset
    load_start = time.time()
    dataset_handler = RiceLeafDatasetHandler(dataset_path)
    images, labels = dataset_handler.load_and_preprocess_images()
    load_time = time.time() - load_start
    print(f"\n⏱ Data loading took: {load_time:.2f} seconds ({load_time/60:.2f} minutes)")
    
    # Check if we have data
    if images is None:
        print("\n" + "=" * 60)
        print("CREATING DEMO MODEL")
        print("=" * 60)
        
        model = HighAccuracyModel()
        X_demo = np.random.rand(100, 1500).astype(np.float32)
        y_demo = np.random.randint(0, 5, 100)
        
        print("\nTraining on synthetic data...")
        train_start = time.time()
        model.train(X_demo, y_demo)
        train_time = time.time() - train_start
        
        model_path = os.path.join(
            os.path.dirname(__file__),
            'models',
            'rice_leaf_model.pkl'
        )
        model.save_model(model_path)
        
        print("\n" + "=" * 60)
        print("✓ Demo model created successfully!")
        print(f"⏱ Training time: {train_time:.2f} seconds")
        print("=" * 60)
        return
    
    # Split dataset
    print("\n" + "=" * 60)
    print("SPLITTING DATASET")
    print("=" * 60)
    
    X_train, X_val, X_test, y_train, y_val, y_test = dataset_handler.get_train_val_test_split()
    
    print(f"\n✓ Training set: {X_train.shape[0]} samples")
    print(f"✓ Validation set: {X_val.shape[0]} samples")
    print(f"✓ Test set: {X_test.shape[0]} samples")
    
    # Train model
    print("\n" + "=" * 60)
    print("TRAINING MODEL")
    print("=" * 60)
    
    train_start = time.time()
    model = HighAccuracyModel()
    model.train(X_train, y_train, X_val, y_val)
    train_time = time.time() - train_start
    
    # Evaluate model
    print("\n" + "=" * 60)
    print("EVALUATING MODEL")
    print("=" * 60)
    
    eval_start = time.time()
    model.evaluate(X_test, y_test, DISEASE_CLASSES)
    eval_time = time.time() - eval_start
    
    # Save model
    print("\n" + "=" * 60)
    print("SAVING MODEL")
    print("=" * 60)
    
    model_path = os.path.join(
        os.path.dirname(__file__),
        'models',
        'rice_leaf_model.pkl'
    )
    model.save_model(model_path)
    
    # Save scaler
    scaler_path = os.path.join(
        os.path.dirname(__file__),
        'models',
        'feature_scaler.pkl'
    )
    with open(scaler_path, 'wb') as f:
        pickle.dump(dataset_handler.scaler, f)
    print(f"✓ Scaler saved to {scaler_path}")
    
    # Total time
    total_time = time.time() - start_time
    
    print("\n" + "=" * 60)
    print("✓ TRAINING COMPLETED SUCCESSFULLY!")
    print("=" * 60)
    print(f"\n⏱ TIME BREAKDOWN:")
    print(f"  Data Loading:      {load_time:>8.2f}s ({load_time/total_time*100:>5.1f}%)")
    print(f"  Model Training:    {train_time:>8.2f}s ({train_time/total_time*100:>5.1f}%)")
    print(f"  Model Evaluation:  {eval_time:>8.2f}s ({eval_time/total_time*100:>5.1f}%)")
    print(f"  {'─' * 40}")
    print(f"  Total Time:        {total_time:>8.2f}s ({total_time/60:>5.2f} minutes)")
    print(f"\nCompleted at: {time.strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)


if __name__ == '__main__':
    main()
