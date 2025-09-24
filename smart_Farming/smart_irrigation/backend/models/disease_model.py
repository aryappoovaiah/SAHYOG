# backend/models/disease_model.py
import numpy as np
from PIL import Image
import io
import random

def predict_disease(image_data):
    """
    Placeholder disease prediction without TensorFlow
    """
    try:
        # Simple image check
        image = Image.open(io.BytesIO(image_data))
        image = image.resize((224, 224))
        
        # Simulate AI prediction
        diseases = ["Healthy", "Tomato Blight", "Powdery Mildew", "Leaf Spot"]
        predicted = random.choice(diseases)
        confidence = round(random.uniform(0.7, 0.95), 2)
        
        return {
            "disease": predicted,
            "confidence": confidence,
            "treatment": "Sample treatment advice",
            "prevention": "Sample prevention tips"
        }
    except Exception as e:
        return {"error": str(e)}