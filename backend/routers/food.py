from fastapi import APIRouter, UploadFile, File, Form
import tensorflow as tf
import numpy as np
from PIL import Image

router = APIRouter()

import json
import os

# Load model once (important)
model = tf.keras.models.load_model("models/food_model.h5")

# Dynamically load the exact array map used during this model's final training sequence
if os.path.exists("models/classes.json"):
    with open("models/classes.json", "r") as f:
        class_names = json.load(f)
else:
    class_names = ['apple', 'banana', 'chocolate', 'dosa', 'idli', 'rice']


food_advice = {

"diabetes": {
"banana":"Avoid",
"apple":"Good",
"rice":"Moderate",
"idli":"Moderate",
"dosa":"Moderate",
"chocolate":"Avoid"
},

"bp": {
"banana":"Good",
"apple":"Good",
"rice":"Moderate",
"idli":"Good",
"dosa":"Moderate",
"chocolate":"Avoid"
}

}


@router.post("/scan-food")
async def scan_food(
    image: UploadFile = File(...),
    disease: str = Form(...)
):

    # Ensure the image explicitly drops possible Alpha channel maps (RGBA -> RGB)
    img = Image.open(image.file).convert('RGB')
    
    # Intelligently center-crop the wider webcam rectangle into a perfect square 
    # to avoid drastically stretching or squishing the banana's visual features
    width, height = img.size
    min_dim = min(width, height)
    left = (width - min_dim) / 2
    top = (height - min_dim) / 2
    right = (width + min_dim) / 2
    bottom = (height + min_dim) / 2
    
    img = img.crop((left, top, right, bottom)).resize((224, 224))

    img_array = np.array(img)
    img_array = np.expand_dims(img_array, axis=0)

    prediction = model.predict(img_array)
    
    # Log the exact softmax guesses to the console to diagnose CNN accuracy
    print(f"--- MODEL PREDICTIONS ---")
    print({class_names[i]: float(prediction[0][i]) for i in range(len(class_names))})
    
    max_confidence = np.max(prediction)
    top_index = np.argmax(prediction)
    food = class_names[top_index]

    if max_confidence < 0.65:
        # Confidence is too low, likely looking at empty space or unrecognized object
        return {
            "food": "Unrecognized",
            "advice": "Please ensure the food is centered and clearly visible."
        }

    advice = food_advice.get(disease, {}).get(food, "No specific advice.")

    return {
        "food": food,
        "advice": advice
    }