import tensorflow as tf
import numpy as np
import cv2
import os

print("TensorFlow version:", tf.__version__)

# ======================================================
# MODEL PATH
# ======================================================

MODEL_PATH = r"C:\Users\Adarsh Sharma\OneDrive\Desktop\major projetc\X-EyeNet\External_eye\external_eye_resnet_model.h5"

# ======================================================
# IMAGE SIZE (Change if your training used another size)
# ======================================================

IMG_SIZE = 224

# ======================================================
# LOAD MODEL
# ======================================================

print("\nLoading model...")

try:
    model = tf.keras.models.load_model(MODEL_PATH, compile=False)
    print("Model loaded successfully!")
except Exception as e:
    print("Model loading failed:", e)
    exit()

# ======================================================
# IMAGE PREPROCESSING
# ======================================================

def preprocess_image(image_path):

    if not os.path.exists(image_path):
        raise FileNotFoundError("Image path not found")

    img = cv2.imread(image_path)

    if img is None:
        raise ValueError("Invalid image file")

    img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

    img = cv2.resize(img, (IMG_SIZE, IMG_SIZE))

    img = img.astype("float32") / 255.0

    img = np.expand_dims(img, axis=0)

    return img


# ======================================================
# PREDICTION FUNCTION
# ======================================================

def predict_eye(image_path):

    img = preprocess_image(image_path)

    prediction = model.predict(img, verbose=0)

    print("\nRaw model output:", prediction)

    # CASE 1 → Sigmoid output
    if prediction.shape[-1] == 1:

        prob = float(prediction[0][0])

        print("Abnormal probability:", round(prob * 100, 2), "%")

        if prob > 0.5:
            result = "ABNORMAL"
        else:
            result = "NORMAL"

    # CASE 2 → Softmax output
    else:

        pred_class = np.argmax(prediction)

        confidence = np.max(prediction)

        print("Confidence:", round(confidence * 100, 2), "%")

        if pred_class == 0:
            result = "NORMAL"
        else:
            result = "ABNORMAL"

    print("\nPrediction Result:", result)


# ======================================================
# USER INPUT LOOP
# ======================================================

def main():

    print("\n===== External Eye Disease Detection =====")

    while True:

        image_path = input("\nEnter image path (or type exit): ")

        if image_path.lower() == "exit":
            print("Exiting...")
            break

        try:
            predict_eye(image_path)

        except Exception as e:
            print("Error:", e)


if __name__ == "__main__":
    main()