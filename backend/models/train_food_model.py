import tensorflow as tf
from tensorflow.keras import layers, models

dataset_path = "../dataset"

img_size = 224
batch_size = 32

train_data = tf.keras.preprocessing.image_dataset_from_directory(
    dataset_path,
    image_size=(img_size, img_size),
    batch_size=batch_size,
    crop_to_aspect_ratio=True
)

import json

class_names = train_data.class_names

# Save class names locally so the backend API can natively read the array mappings implicitly
with open("models/classes.json", "w") as f:
    json.dump(class_names, f)

# Utilize Transfer Learning (knowledge transfer from millions of images)
base_model = tf.keras.applications.MobileNetV2(
    input_shape=(img_size, img_size, 3),
    include_top=False, 
    weights='imagenet'
)
# Freeze the pre-trained brain so we only train the final classification layer
base_model.trainable = False 

model = models.Sequential([
    layers.Input(shape=(img_size, img_size, 3)),
    # MobileNetV2 strictly expects pixels in range [-1, 1]
    layers.Rescaling(1./127.5, offset=-1),
    
    layers.RandomFlip("horizontal"),
    layers.RandomRotation(0.2),
    layers.RandomZoom(0.2),

    base_model,
    layers.GlobalAveragePooling2D(),
    layers.Dense(128, activation='relu'),
    layers.Dropout(0.4),
    layers.Dense(len(class_names), activation='softmax')
])

model.compile(
    optimizer='adam',
    loss='sparse_categorical_crossentropy',
    metrics=['accuracy']
)

print("Starting Transfer Learning loop for 10 epochs. High accuracy expected...")
model.fit(train_data, epochs=10)

model.save("models/food_model.h5")

print("Transfer Learning complete! Brain upgraded.")