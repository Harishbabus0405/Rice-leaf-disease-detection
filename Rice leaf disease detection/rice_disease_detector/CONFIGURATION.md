# 🔧 Configuration Reference Guide

This document provides detailed configuration options for the Rice Leaf Disease Detection system.

## Table of Contents
1. [Model Training Configuration](#model-training-configuration)
2. [Flask Application Configuration](#flask-application-configuration)
3. [Image Processing Configuration](#image-processing-configuration)
4. [Advanced Settings](#advanced-settings)

---

## Model Training Configuration

### Location: `model_training.py` (Lines 20-28)

```python
# Image Configuration
IMG_SIZE = 224                    # Input image size (pixels)
                                  # Options: 128, 224, 256, 512
                                  # Larger = slower but potentially more accurate

# Training Configuration
BATCH_SIZE = 32                   # Samples per batch
                                  # Options: 8, 16, 32, 64
                                  # Reduce if OOM errors occur

EPOCHS = 20                       # Maximum training epochs
                                  # Early stopping will exit early
                                  # Options: 10, 20, 50, 100

LEARNING_RATE = 0.001            # Adam optimizer learning rate
                                  # Typical range: 0.0001 to 0.01
                                  # Lower = more stable, slower learning
                                  # Higher = faster learning, less stable

VALIDATION_SPLIT = 0.2           # Fraction used for validation
                                  # Options: 0.1 (90/10), 0.2 (80/20), 0.3 (70/30)
```

### CNN Architecture Configuration

#### Modify Conv Blocks (for deeper model):
```python
# In build_model() method, add more conv blocks:

# Block 5 (Optional - for larger model)
layers.Conv2D(512, (3, 3), activation='relu', padding='same'),
layers.BatchNormalization(),
layers.Conv2D(512, (3, 3), activation='relu', padding='same'),
layers.BatchNormalization(),
layers.MaxPooling2D((2, 2)),
layers.Dropout(0.25),
```

#### Modify Dense Layers:
```python
# Increase complexity for better accuracy:
layers.Dense(1024, activation='relu'),      # Increase from 512
layers.BatchNormalization(),
layers.Dropout(0.6),                        # Increase dropout

layers.Dense(512, activation='relu'),       # Increase from 256
layers.BatchNormalization(),
layers.Dropout(0.5),
```

### Data Augmentation Configuration

#### Location: `get_data_augmentation()` method

```python
ImageDataGenerator(
    rotation_range=20,            # Rotate ±20 degrees
                                  # Increase: 40 for more variation
    width_shift_range=0.2,        # Shift width by 20%
                                  # Increase: 0.4 for more variation
    height_shift_range=0.2,       # Shift height by 20%
                                  # Increase: 0.4 for more variation
    shear_range=0.2,              # Shear by 20%
                                  # Increase: 0.4 for more variation
    zoom_range=0.2,               # Zoom 20%
                                  # Increase: 0.4 for more variation
    horizontal_flip=True,         # Enable horizontal flip
    fill_mode='nearest'           # Fill mode: 'nearest', 'reflect', 'wrap'
)
```

### Early Stopping Configuration

#### Location: `train()` method

```python
keras.callbacks.EarlyStopping(
    monitor='val_loss',           # Monitor validation loss
                                  # Options: 'val_loss', 'val_accuracy'
    patience=5,                   # Stop after 5 epochs without improvement
                                  # Increase: 10 for more patience
    restore_best_weights=True     # Restore best model weights
)
```

### Learning Rate Scheduling

#### Location: `train()` method

```python
keras.callbacks.ReduceLROnPlateau(
    monitor='val_loss',           # Monitor metric
    factor=0.5,                   # Multiply LR by 0.5 when triggered
                                  # Options: 0.1, 0.2, 0.5
    patience=3,                   # Wait 3 epochs before reducing
                                  # Increase: 5 for more patience
    min_lr=1e-7                   # Minimum learning rate threshold
                                  # Options: 1e-7, 1e-6, 1e-5
)
```

---

## Flask Application Configuration

### Location: `app.py` (Lines 1-30)

```python
# Flask Core Configuration
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # Max upload size: 16 MB
                                                      # Increase: 32 * 1024 * 1024 for larger files
app.config['UPLOAD_FOLDER'] = 'static/uploads'       # Upload directory
                                                      # Can change to any path

# Model Configuration
IMG_SIZE = 224                    # Must match training IMG_SIZE
MODEL_PATH = 'models/rice_leaf_model.h5'            # Path to trained model

# Image Upload Configuration
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp'}
                                  # Allowed file formats
                                  # Add: 'webp', 'tiff' if needed
```

### Server Configuration

#### Location: `if __name__ == '__main__':` (Line ~230)

```python
app.run(
    debug=True,                   # Enable debug mode
                                  # Set False for production
    host='0.0.0.0',              # Listen on all interfaces
                                  # Options: '127.0.0.1' (localhost only)
    port=5000                     # Server port
                                  # Options: 5000, 8000, 8080, 3000
)
```

### Change Server Port:
```python
# Original:
app.run(debug=True, host='0.0.0.0', port=5000)

# Changed to 8000:
app.run(debug=True, host='0.0.0.0', port=8000)

# Now access: http://localhost:8000
```

### Disable Debug Mode (Production):
```python
# For production deployment:
app.run(debug=False, host='0.0.0.0', port=5000)
```

---

## Image Processing Configuration

### Preprocessing Parameters

#### In `preprocess_image()` function (app.py):

```python
# Current implementation:
img = cv2.resize(img, (IMG_SIZE, IMG_SIZE))  # Resize to 224x224
img = img / 255.0                             # Normalize to [0, 1]

# Optional: Add Gaussian blur for denoising
img = cv2.GaussianBlur(img, (5, 5), 0)      # Add before resizing

# Optional: Add histogram equalization for contrast
img = cv2.equalizeHist(img)                 # Add for better contrast
```

### Color Space Options

#### Default (RGB):
```python
img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
```

#### Alternative (Grayscale):
```python
img = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
img = np.expand_dims(img, axis=-1)          # Add channel dimension
```

#### Alternative (HSV):
```python
img = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
```

---

## Advanced Settings

### GPU Configuration

#### Enable GPU Memory Growth:
```python
# In model_training.py or app.py:
import tensorflow as tf

gpus = tf.config.list_physical_devices('GPU')
for gpu in gpus:
    tf.config.experimental.set_memory_growth(gpu, True)
```

#### Force CPU Only:
```python
import os
os.environ['CUDA_VISIBLE_DEVICES'] = '-1'  # Disable GPU
```

### Model Optimization

#### Convert to TensorFlow Lite:
```python
import tensorflow as tf

# After loading model:
converter = tf.lite.TFLiteConverter.from_keras_model(model)
tflite_model = converter.convert()

# Save:
with open('model.tflite', 'wb') as f:
    f.write(tflite_model)
```

#### Quantization (for faster inference):
```python
converter = tf.lite.TFLiteConverter.from_keras_model(model)
converter.optimizations = [tf.lite.Optimize.DEFAULT]
tflite_model = converter.convert()
```

### Batch Prediction

#### Modify app.py to support batch predictions:
```python
@app.route('/batch-upload', methods=['POST'])
def batch_upload():
    files = request.files.getlist('files')  # Multiple files
    results = []
    
    for file in files:
        # Process each file
        prediction, error = predict_disease(filepath)
        results.append(prediction)
    
    return jsonify({'results': results})
```

---

## Optimization Recommendations

### For Better Accuracy
```python
IMG_SIZE = 256                    # Increase resolution
BATCH_SIZE = 16                   # Reduce batch size
EPOCHS = 50                       # Train longer
LEARNING_RATE = 0.0001           # Lower learning rate
VALIDATION_SPLIT = 0.15          # Use more training data
```

### For Faster Training
```python
IMG_SIZE = 128                    # Reduce resolution
BATCH_SIZE = 64                   # Increase batch size
EPOCHS = 10                       # Train less
LEARNING_RATE = 0.001            # Keep default
```

### For Inference Speed
```python
IMG_SIZE = 128                    # Smaller input
# Use TensorFlow Lite
# Enable GPU
# Use quantization
```

### For Limited RAM/VRAM
```python
IMG_SIZE = 128                    # Reduce resolution
BATCH_SIZE = 8                    # Very small batches
EPOCHS = 10                       # Less training
# Reduce model layers
# Use checkpoint saving
```

---

## Environment Variables

### Create `.env` file:
```
FLASK_ENV=development
FLASK_DEBUG=True
MODEL_PATH=models/rice_leaf_model.h5
UPLOAD_FOLDER=static/uploads
MAX_UPLOAD_MB=16
```

### Load in app.py:
```python
from dotenv import load_dotenv
import os

load_dotenv()

app.config['UPLOAD_FOLDER'] = os.getenv('UPLOAD_FOLDER', 'static/uploads')
MAX_SIZE = int(os.getenv('MAX_UPLOAD_MB', 16)) * 1024 * 1024
```

---

## Database Configuration (Optional)

### Add SQLAlchemy for upload history:
```bash
pip install flask-sqlalchemy
```

### Configure in app.py:
```python
from flask_sqlalchemy import SQLAlchemy

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///predictions.db'
db = SQLAlchemy(app)

class Prediction(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    filename = db.Column(db.String(100))
    disease = db.Column(db.String(50))
    confidence = db.Column(db.Float)
    timestamp = db.Column(db.DateTime, default=datetime.datetime.utcnow)
```

---

## CORS Configuration (for API access)

### Add Cross-Origin Support:
```bash
pip install flask-cors
```

### Configure in app.py:
```python
from flask_cors import CORS

CORS(app)  # Enable CORS for all routes

# Or specific routes:
CORS(app, resources={
    r"/upload": {"origins": "http://localhost:3000"},
    r"/info": {"origins": "*"}
})
```

---

## Logging Configuration

### Add Logging:
```python
import logging

logging.basicConfig(
    filename='app.log',
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

# In prediction endpoint:
logger.info(f"Prediction made: {disease} with confidence {confidence}")
```

---

## Security Configuration

### Add CSRF Protection:
```bash
pip install flask-wtf
```

### Configure in app.py:
```python
from flask_wtf.csrf import CSRFProtect

csrf = CSRFProtect(app)

@app.route('/upload', methods=['POST'])
@csrf.exempt  # If using CSRF token
def upload_file():
    # Existing code
```

### Rate Limiting:
```bash
pip install flask-limiter
```

### Configure:
```python
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

limiter = Limiter(
    app=app,
    key_func=get_remote_address,
    default_limits=["200 per day", "50 per hour"]
)

@app.route('/upload', methods=['POST'])
@limiter.limit("5 per minute")
def upload_file():
    # Existing code
```

---

## Performance Tuning

### Use Threading for Predictions:
```python
from threading import Thread

def predict_async(filepath, callback):
    prediction, error = predict_disease(filepath)
    callback(prediction, error)

# In upload endpoint:
thread = Thread(target=predict_async, args=(filepath, handle_result))
thread.start()
```

### Cache Models:
```python
from functools import lru_cache

@lru_cache(maxsize=1)
def load_model():
    return keras.models.load_model(MODEL_PATH)
```

---

## Testing Configuration

### Add pytest:
```bash
pip install pytest pytest-flask
```

### Create `test_app.py`:
```python
def test_upload(client):
    response = client.post('/upload',
        data={'file': (open('test.jpg', 'rb'), 'test.jpg')}
    )
    assert response.status_code == 200
    assert response.json['success'] == True
```

---

## Version Summary

| Component | Default | Min | Max | Notes |
|-----------|---------|-----|-----|-------|
| IMG_SIZE | 224 | 64 | 512 | Must match training |
| BATCH_SIZE | 32 | 4 | 256 | Reduce if OOM |
| EPOCHS | 20 | 5 | 100 | Early stop active |
| LR | 0.001 | 0.0001 | 0.1 | Adam optimizer |
| Port | 5000 | 1024 | 65535 | Any available |
| Max Upload | 16 MB | 1 MB | 1 GB | Security limit |

---

**Configuration Guide Version**: 1.0
**Last Updated**: December 2024
**Compatible With**: Rice Leaf Disease Detection v1.0
