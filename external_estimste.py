import tensorflow as tf
import numpy as np
import cv2
import os
from bing_image_downloader import downloader

# ======================================================
# SETTINGS
# ======================================================

MODEL_PATH = r"C:\Users\Adarsh Sharma\OneDrive\Desktop\major projetc\X-EyeNet\External_eye\external_eye_resnet_model.h5"

DOWNLOAD_FOLDER = "external_eye_test_images"

IMG_SIZE = 224

NUM_IMAGES = 30

# ======================================================
# DOWNLOAD IMAGES FROM WEB
# ======================================================

print("Downloading external eye images...")

downloader.download(
    "human eye close up",
    limit=NUM_IMAGES,
    output_dir=DOWNLOAD_FOLDER,
    adult_filter_off=True,
    force_replace=False
)

# folder where images will be stored
image_folder = os.path.join(DOWNLOAD_FOLDER, "human eye close up")

print("Images downloaded to:", image_folder)

# ======================================================
# LOAD MODEL
# ======================================================

print("\nLoading model...")

model = tf.keras.models.load_model(MODEL_PATH, compile=False)

print("Model loaded!")

# ======================================================
# IMAGE PREPROCESSING
# ======================================================

def preprocess_image(image_path):

    img = cv2.imread(image_path)

    if img is None:
        return None

    img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

    img = cv2.resize(img, (IMG_SIZE, IMG_SIZE))

    img = img.astype("float32") / 255.0

    img = np.expand_dims(img, axis=0)

    return img


# ======================================================
# RUN VALIDATION
# ======================================================

normal_count = 0
abnormal_count = 0

print("\nRunning predictions...\n")

for file in os.listdir(image_folder):

    path = os.path.join(image_folder, file)

    img = preprocess_image(path)

    if img is None:
        continue

    pred = model.predict(img, verbose=0)

    # sigmoid model
    if pred.shape[-1] == 1:

        prob = float(pred[0][0])

        if prob > 0.5:
            result = "ABNORMAL"
            abnormal_count += 1
        else:
            result = "NORMAL"
            normal_count += 1

    else:

        pred_class = np.argmax(pred)

        if pred_class == 0:
            result = "NORMAL"
            normal_count += 1
        else:
            result = "ABNORMAL"
            abnormal_count += 1

    print(f"{file} → {result}")

# ======================================================
# FINAL STATISTICS
# ======================================================

total = normal_count + abnormal_count

print("\n==============================")
print("Validation Summary")
print("==============================")

print("Total images:", total)
print("Normal predicted:", normal_count)
print("Abnormal predicted:", abnormal_count)

reduction = (normal_count / total) * 100

print("\nPotential fundus scan reduction:", round(reduction,2), "%")