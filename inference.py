import tensorflow as tf
from tensorflow.keras.preprocessing import image
from tensorflow.keras.applications.mobilenet_v2 import preprocess_input
import numpy as np

# 1. Define the 10 skin disease classes (Mapping based on training indices)
CLASS_NAMES = [
    'Eczema',
    'Warts Molluscum and other Viral Infections',
    'Melanoma',
    'Atopic Dermatitis',
    'Basal Cell Carcinoma (BCC)',
    'Melanocytic Nevi (NV)',
    'Benign Keratosis-like Lesions (BKL)',
    'Psoriasis pictures Lichen Planus and related diseases',
    'Seborrheic Keratoses and other Benign Tumors',
    'Tinea Ringworm Candidiasis and other Fungal Infections'
]

def load_skin_model(model_path='best_skin_model.keras'):
    """
    Loads the trained Keras model from the specified file path.
    """
    try:
        model = tf.keras.models.load_model(model_path)
        print("✅ Model loaded successfully!")
        return model
    except Exception as e:
        print(f"❌ Error loading model: {e}")
        return None

def predict_skin_disease(model, img_path):
    """
    Preprocesses the input image and returns the predicted disease 
    and its associated confidence score.
    """
    # Load and resize image to 224x224 pixels (Standard for MobileNetV2)
    img = image.load_img(img_path, target_size=(224, 224))
    
    # Convert image to a NumPy array
    img_array = image.img_to_array(img)
    
    # Expand dimensions to create a batch (Shape: (1, 224, 224, 3))
    img_array = np.expand_dims(img_array, axis=0)
    
    # Apply MobileNetV2 specific preprocessing (scaling pixel values to [-1, 1])
    img_array = preprocess_input(img_array)
    
    # Perform model inference
    predictions = model.predict(img_array)
    
    # Extract the highest probability score and the corresponding class index
    score = predictions[0]
    best_index = np.argmax(score)
    
    # Return structured prediction result
    result = {
        "disease": CLASS_NAMES[best_index],
        "confidence": float(score[best_index])
    }
    
    return result

# --- Optional block for local testing ---
if __name__ == "__main__":
    # Path to a sample skin image for validation
    test_image_path = "v-nevus-sebaceous-51.jpg" 
    
    model = load_skin_model()
    if model:
        prediction = predict_skin_disease(model, test_image_path)
        print(f"\n--- Prediction Result ---")
        print(f"Disease: {prediction['disease']}")
        print(f"Confidence: {prediction['confidence']:.2%}")