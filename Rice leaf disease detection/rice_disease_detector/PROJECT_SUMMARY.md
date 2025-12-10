# PROJECT SUMMARY - Rice Leaf Disease Detection System

## 📁 Complete Folder Structure

```
rice_disease_detector/
│
├── app.py                              # Flask web application (main entry point for web server)
├── model_training.py                   # Model training script (trains the CNN model)
├── requirements.txt                    # Python dependencies
├── README.md                           # Full documentation and instructions
│
├── models/                             # Directory for saving trained models
│   └── rice_leaf_model.h5             # Trained CNN model (generated after training)
│
├── templates/                          # HTML templates for Flask
│   └── index.html                     # Main web interface
│
├── static/                             # Static assets
│   ├── css/                           # CSS stylesheets (optional, styles in index.html)
│   └── uploads/                       # Uploaded images from users
│
└── Rice Leaf Disease Images/          # Training dataset (parent directory level)
    ├── Bacterialblight/               # Bacterial Blight disease images
    ├── Blast/                         # Blast disease images
    ├── Brownspot/                     # Brown Spot disease images
    └── Tungro/                        # Tungro disease images
```

## 📋 Files Created

### 1. **app.py** - Flask Web Application
- **Purpose**: Main web server and API backend
- **Key Functions**:
  - Image upload endpoint (`/upload`)
  - Disease prediction and classification
  - Disease information API (`/info`)
  - Static file serving
- **Features**:
  - Disease information dictionary (4 diseases + Healthy)
  - Image preprocessing pipeline
  - Model inference with confidence scores
  - File validation and security
  - Error handling

### 2. **model_training.py** - Model Training Script
- **Purpose**: Train CNN model on disease images
- **Key Classes**:
  - `RiceLeafDatasetHandler`: Image loading, preprocessing, augmentation
  - `RiceDiseaseModel`: CNN architecture and training
- **Features**:
  - 4-class disease classification
  - Data augmentation (rotation, zoom, flip, shift)
  - Batch normalization and dropout
  - Early stopping and learning rate scheduling
  - Model evaluation metrics
  - Automatic model saving

### 3. **templates/index.html** - Web Interface
- **Purpose**: User-facing website
- **Features**:
  - Drag-and-drop image upload
  - Image preview
  - Real-time disease prediction display
  - Reason and solution display
  - Responsive design (mobile-friendly)
  - Beautiful gradient UI
  - Loading animations

### 4. **requirements.txt** - Dependencies
```
flask==3.0.0
tensorflow==2.14.0
keras==2.14.0
opencv-python==4.8.1.78
numpy==1.24.3
scikit-learn==1.3.2
Werkzeug==3.0.1
Pillow==10.1.0
python-dotenv==1.0.0
```

### 5. **README.md** - Documentation
- **Contents**:
  - Project overview and features
  - Installation instructions
  - Usage guide (step-by-step)
  - Model architecture details
  - Disease information database
  - API documentation
  - Configuration options
  - Troubleshooting guide
  - Performance metrics

## 🎯 Key Components

### Disease Information Database
```python
DISEASE_INFO = {
    'Bacterialblight': {
        'name': 'Bacterial Blight',
        'reason': ['Caused by Xanthomonas oryzae...', ...],
        'solution': ['Use resistant varieties...', ...]
    },
    'Blast': {
        'name': 'Leaf Blast',
        'reason': ['Caused by Magnaporthe oryzae...', ...],
        'solution': ['Use blast-resistant varieties...', ...]
    },
    'Brownspot': {
        'name': 'Brown Spot',
        'reason': ['Caused by Bipolaris oryzae...', ...],
        'solution': ['Use certified disease-free seed...', ...]
    },
    'Tungro': {
        'name': 'Tungro (Virus)',
        'reason': ['Caused by RTBV virus...', ...],
        'solution': ['Use Tungro-resistant varieties...', ...]
    },
    'Healthy': {
        'name': 'Healthy',
        'reason': ['No visible disease...', ...],
        'solution': ['Continue maintenance...', ...]
    }
}
```

### CNN Model Architecture
```
Input: 224×224×3 images
    ↓
Conv2D(32) + BatchNorm + Conv2D(32) + MaxPool + Dropout(0.25)
    ↓
Conv2D(64) + BatchNorm + Conv2D(64) + MaxPool + Dropout(0.25)
    ↓
Conv2D(128) + BatchNorm + Conv2D(128) + MaxPool + Dropout(0.25)
    ↓
Conv2D(256) + BatchNorm + Conv2D(256) + MaxPool + Dropout(0.25)
    ↓
Flatten → Dense(512) + Dropout(0.5) → Dense(256) + Dropout(0.5) → Dense(4)
    ↓
Output: 4 disease classes with softmax activation
```

## 🚀 Quick Start Commands

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Train the Model
```bash
python model_training.py
```

### 3. Run the Web Application
```bash
python app.py
```

### 4. Access the Website
```
http://localhost:5000
```

## 📊 Supported Diseases

| Disease | Disease Class | Causal Agent |
|---------|---------------|--------------|
| Bacterial Blight | Bacterialblight | Xanthomonas oryzae |
| Leaf Blast | Blast | Magnaporthe oryzae |
| Brown Spot | Brownspot | Bipolaris oryzae |
| Tungro (Virus) | Tungro | Rice Tungro Bacilliform Virus |
| Healthy | Healthy | None |

## 🔧 Configuration Options

### In `model_training.py`:
```python
IMG_SIZE = 224              # Image resolution
BATCH_SIZE = 32            # Training batch size
EPOCHS = 20                # Maximum epochs (with early stopping)
LEARNING_RATE = 0.001      # Adam optimizer learning rate
VALIDATION_SPLIT = 0.2     # 20% validation split
```

### In `app.py`:
```python
MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max upload
IMG_SIZE = 224                          # Prediction image size
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp'}
```

## 🎨 Web Interface Features

1. **Header Section**
   - Project title: "Rice Leaf Disease Detection"
   - Subtitle: "Advanced AI-powered disease detection system"
   - Gradient background (purple to pink)

2. **Upload Section**
   - Large, clickable upload button
   - File name display
   - Support for drag-and-drop

3. **Preview Section**
   - Displays selected image
   - Shows before prediction results

4. **Results Section**
   - Disease name and confidence score
   - Confidence bar visualization
   - Disease reasons list
   - Treatment solutions list
   - Clear button to reset

5. **Responsive Design**
   - Works on desktop, tablet, mobile
   - Adaptive font sizes
   - Touch-friendly buttons

## 📈 Model Training Process

### Step 1: Data Loading
- Loads images from dataset folders
- Converts BGR (OpenCV) to RGB
- Resizes all images to 224×224

### Step 2: Normalization
- Divides pixel values by 255 (0-1 range)
- Standardizes input for neural network

### Step 3: Train/Validation Split
- 80% training, 20% validation
- Stratified split (maintains class proportions)

### Step 4: Data Augmentation
- Random rotation (±20°)
- Random width/height shift (±20%)
- Random shear (±20°)
- Random zoom (±20%)
- Horizontal flip (50% chance)
- Prevents overfitting

### Step 5: Model Training
- Adam optimizer with learning rate 0.001
- Early stopping (patience=5 epochs)
- Learning rate reduction (factor=0.5, patience=3)
- Sparse categorical crossentropy loss

### Step 6: Evaluation
- Validates on held-out validation set
- Reports accuracy and loss metrics
- Saves best model as `rice_leaf_model.h5`

## 🔗 API Endpoints

### Endpoint: POST /upload
**Upload image and get prediction**
```bash
curl -X POST -F "file=@leaf.jpg" http://localhost:5000/upload
```

**Response:**
```json
{
    "success": true,
    "file_url": "/static/uploads/timestamp_leaf.jpg",
    "disease_name": "Bacterial Blight",
    "disease_class": "Bacterialblight",
    "confidence": 92.5,
    "reasons": [
        "Caused by Xanthomonas oryzae pv. oryzae...",
        "Spreads through contaminated water..."
    ],
    "solutions": [
        "Use resistant rice varieties...",
        "Practice proper field sanitation..."
    ]
}
```

### Endpoint: GET /info
**Get all disease information**
```bash
curl http://localhost:5000/info
```

**Response:** JSON object with all diseases and their info

## 💾 Storage Details

### Models Directory
- **rice_leaf_model.h5**: Trained Keras model (~50-100 MB)

### Uploads Directory
- **Format**: JPEG/PNG images with timestamp prefix
- **Auto-delete**: Optional (can be implemented)
- **Structure**: `static/uploads/YYYYMMDD_HHMMSS_filename.ext`

## 🎓 For Training Data

Organize your dataset as:
```
Rice Leaf Disease Images/
├── Bacterialblight/
│   ├── image_001.jpg
│   ├── image_002.jpg
│   └── ... (50-500+ images)
├── Blast/
│   └── ... (images)
├── Brownspot/
│   └── ... (images)
└── Tungro/
    └── ... (images)
```

**Recommended minimum**: 100 images per class
**Optimal**: 500+ images per class for best accuracy

## ✅ Features Implemented

- ✅ CNN model training with data augmentation
- ✅ Image preprocessing (resize, normalize)
- ✅ Train/validation split with stratification
- ✅ Early stopping and learning rate scheduling
- ✅ Model saving and loading
- ✅ Flask REST API with file upload
- ✅ Disease prediction with confidence scores
- ✅ Disease information database (4 diseases)
- ✅ Responsive web interface
- ✅ Drag-and-drop file upload
- ✅ Image preview functionality
- ✅ Beautiful UI with gradient colors
- ✅ Complete documentation
- ✅ Error handling and validation
- ✅ Mobile-friendly design

## 🔍 Testing the Application

1. **Start Flask Server**:
   ```bash
   python app.py
   ```

2. **Open Browser**:
   ```
   http://localhost:5000
   ```

3. **Upload Test Image**:
   - Click upload button or drag image
   - Select a rice leaf disease image

4. **View Results**:
   - See disease prediction
   - Read disease reasons
   - View treatment solutions

## 🐛 Debugging Tips

- **Check Model Loading**: See console output when app starts
- **Enable Debug Mode**: Already enabled in `app.py`
- **Check Logs**: Monitor Flask console for errors
- **Validate Images**: Ensure uploaded images are valid JPG/PNG
- **GPU Usage**: Check TensorFlow logs for GPU availability

## 📝 Notes

- Model file is ~50-100 MB depending on weights
- First prediction takes slightly longer (model warm-up)
- Server uses port 5000 (change if needed)
- Uploads are stored in `static/uploads/` (auto-created)
- Model is loaded once at startup

---

**Project Status**: ✅ Complete and Ready to Use
**Version**: 1.0.0
**Last Updated**: December 2024
