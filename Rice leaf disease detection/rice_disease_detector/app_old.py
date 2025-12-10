"""
Rice Leaf Disease Detection - Flask Web Application
This app allows users to upload rice leaf images and get disease predictions.
"""

import os
import numpy as np
from flask import Flask, render_template, request, jsonify
from werkzeug.utils import secure_filename
import tensorflow as tf
from tensorflow import keras
import cv2
from datetime import datetime
import json

# Initialize Flask app
app = Flask(__name__)

# Configuration
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
app.config['UPLOAD_FOLDER'] = 'static/uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp'}

# Model configuration
IMG_SIZE = 224
MODEL_PATH = 'models/rice_leaf_model.h5'

# Disease Classes
DISEASE_CLASSES = ['Bacterialblight', 'Blast', 'Brownspot', 'Tungro']

# Disease Information Dictionary
DISEASE_INFO = {
    'Bacterialblight': {
        'name': 'Bacterial Blight',
        'reason': [
            'Caused by the bacterium Xanthomonas oryzae pv. oryzae (Xoo)',
            'Spreads through contaminated water, insects, and infected seeds',
            'Thrives in warm, wet conditions with high humidity',
            'More severe in nitrogen-rich environments'
        ],
        'solution': [
            'Use resistant rice varieties (XF11, Improved Samba Mahsuri)',
            'Practice proper field sanitation and crop rotation',
            'Apply copper-based bactericides (Bordeaux mixture 1%)',
            'Avoid overhead irrigation; use drip irrigation if possible',
            'Implement strict seed treatment with hot water (54°C for 30 minutes)',
            'Remove infected plants immediately to prevent spread',
            'Maintain proper spacing for better air circulation'
        ]
    },
    'Blast': {
        'name': 'Leaf Blast',
        'reason': [
            'Caused by fungus Magnaporthe oryzae (formerly Pyricularia oryzae)',
            'Spreads through air-borne spores and water splash',
            'Thrives in cool, wet weather with temperatures 20-28°C',
            'High humidity (>90%) and poor air circulation promote disease'
        ],
        'solution': [
            'Use blast-resistant varieties (Tetep, TN1, Babawee)',
            'Apply fungicides: Tricyclazole or Carbendazim 0.1% solution',
            'Spray at first sign of disease and repeat every 10-14 days',
            'Ensure proper drainage and avoid waterlogging',
            'Reduce nitrogen fertilizer application',
            'Practice roguing (removal of infected plants)',
            'Maintain field bunds to prevent water accumulation',
            'Avoid planting in low-lying areas prone to water stagnation'
        ]
    },
    'Brownspot': {
        'name': 'Brown Spot',
        'reason': [
            'Caused by fungus Bipolaris oryzae (Drechslera oryzae)',
            'Spreads through infected seeds, soil, and crop debris',
            'Favored by warm, humid conditions (25-30°C)',
            'More severe with poor nutrition, especially potassium deficiency'
        ],
        'solution': [
            'Use certified disease-free seed from reliable sources',
            'Treat seeds with Carbendazim or Thiram (0.2%)',
            'Apply fungicides: Mancozeb or Carbendazim 0.1% regularly',
            'Spray every 7-10 days starting from early stages',
            'Maintain balanced nutrition, especially potassium fertilizer',
            'Ensure good drainage and avoid water stagnation',
            'Remove crop debris after harvest completely',
            'Practice crop rotation with non-rice crops'
        ]
    },
    'Tungro': {
        'name': 'Tungro (Virus)',
        'reason': [
            'Caused by Rice Tungro Bacilliform Virus (RTBV)',
            'Transmitted by green leafhoppers (Nephotettix species)',
            'Spreads through infected plant material and vector insects',
            'More prevalent during warm season with high insect population'
        ],
        'solution': [
            'Use Tungro-resistant varieties (IR24, IR28, IR50, IR52)',
            'Control vector insects (green leafhoppers) with insecticides',
            'Spray Imidacloprid or Thiamethoxam 0.003% for vector control',
            'Establish barrier crops and maintain weed-free fields',
            'Remove infected plants immediately to prevent spread',
            'Avoid planting near infected rice fields',
            'Use clean, certified seeds from disease-free nurseries',
            'Delay planting during peak leafhopper seasons if possible'
        ]
    },
    'Healthy': {
        'name': 'Healthy',
        'reason': [
            'The rice leaf shows no signs of disease',
            'Leaf color and texture are normal',
            'No visible lesions, discoloration, or abnormalities present'
        ],
        'solution': [
            'Continue with regular maintenance practices',
            'Monitor the crop regularly for any disease symptoms',
            'Maintain proper irrigation and drainage',
            'Apply balanced nutrition according to soil test recommendations',
            'Implement Integrated Pest Management (IPM) strategies',
            'Keep field clean and remove weeds regularly',
            'Maintain proper plant spacing for air circulation'
        ]
    }
}

# Global model variable
model = None


def load_model():
    """Load the trained model"""
    global model
    try:
        if os.path.exists(MODEL_PATH):
            model = keras.models.load_model(MODEL_PATH)
            print(f"Model loaded successfully from {MODEL_PATH}")
        else:
            print(f"Warning: Model file not found at {MODEL_PATH}")
            print("Please train the model first using model_training.py")
    except Exception as e:
        print(f"Error loading model: {e}")


def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def preprocess_image(image_path):
    """Preprocess image for prediction"""
    try:
        # Read image
        img = cv2.imread(image_path)
        if img is None:
            raise ValueError("Could not read image file")
        
        # Convert BGR to RGB
        img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        
        # Resize to model input size
        img = cv2.resize(img, (IMG_SIZE, IMG_SIZE))
        
        # Normalize to [0, 1]
        img = img / 255.0
        
        # Add batch dimension
        img = np.expand_dims(img, axis=0)
        
        return img
    except Exception as e:
        print(f"Error preprocessing image: {e}")
        return None


def predict_disease(image_path):
    """Predict disease class from image"""
    if model is None:
        return None, "Model not loaded. Please check logs."
    
    try:
        # Preprocess image
        preprocessed_img = preprocess_image(image_path)
        if preprocessed_img is None:
            return None, "Failed to preprocess image"
        
        # Make prediction
        predictions = model.predict(preprocessed_img)
        predicted_class_idx = np.argmax(predictions[0])
        confidence = float(predictions[0][predicted_class_idx])
        
        # Get predicted class name
        if predicted_class_idx < len(DISEASE_CLASSES):
            predicted_class = DISEASE_CLASSES[predicted_class_idx]
        else:
            return None, "Invalid prediction index"
        
        # Map to disease info (handle naming differences)
        class_map = {
            'Bacterialblight': 'Bacterialblight',
            'Blast': 'Blast',
            'Brownspot': 'Brownspot',
            'Tungro': 'Tungro'
        }
        
        disease_key = class_map.get(predicted_class, predicted_class)
        
        return {
            'class': predicted_class,
            'disease_key': disease_key,
            'confidence': confidence,
            'info': DISEASE_INFO.get(disease_key, DISEASE_INFO['Healthy'])
        }, None
    
    except Exception as e:
        return None, f"Prediction error: {str(e)}"


# Create upload folder if it doesn't exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Load model on startup
load_model()


@app.route('/')
def index():
    """Render main page"""
    return render_template('index.html')


@app.route('/upload', methods=['POST'])
def upload_file():
    """Handle file upload and prediction"""
    
    # Check if file is in request
    if 'file' not in request.files:
        return jsonify({'success': False, 'message': 'No file provided'}), 400
    
    file = request.files['file']
    
    # Check if file is empty
    if file.filename == '':
        return jsonify({'success': False, 'message': 'No file selected'}), 400
    
    # Check if file is allowed
    if not allowed_file(file.filename):
        return jsonify({
            'success': False,
            'message': 'Invalid file type. Allowed: ' + ', '.join(ALLOWED_EXTENSIONS)
        }), 400
    
    try:
        # Save file
        filename = secure_filename(file.filename)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S_')
        filename = timestamp + filename
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        
        # Create uploads directory if needed
        os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
        file.save(filepath)
        
        # Make prediction
        prediction, error = predict_disease(filepath)
        
        if error:
            return jsonify({
                'success': False,
                'message': error
            }), 500
        
        if prediction is None:
            return jsonify({
                'success': False,
                'message': 'Prediction failed'
            }), 500
        
        # Prepare response
        response = {
            'success': True,
            'file_url': f'/{filepath}',
            'disease_name': DISEASE_INFO[prediction['disease_key']]['name'],
            'disease_class': prediction['class'],
            'confidence': round(prediction['confidence'] * 100, 2),
            'reasons': DISEASE_INFO[prediction['disease_key']]['reason'],
            'solutions': DISEASE_INFO[prediction['disease_key']]['solution']
        }
        
        return jsonify(response), 200
    
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Server error: {str(e)}'
        }), 500


@app.route('/info', methods=['GET'])
def get_disease_info():
    """Get all disease information"""
    return jsonify(DISEASE_INFO), 200


@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({'success': False, 'message': 'Endpoint not found'}), 404


@app.errorhandler(500)
def server_error(error):
    """Handle 500 errors"""
    return jsonify({'success': False, 'message': 'Internal server error'}), 500


if __name__ == '__main__':
    print("\n" + "="*60)
    print("Rice Leaf Disease Detection - Flask Web App")
    print("="*60)
    print(f"Model status: {'Loaded' if model else 'Not Loaded'}")
    print("Starting Flask server...")
    print("Visit: http://localhost:5000")
    print("="*60 + "\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000)
