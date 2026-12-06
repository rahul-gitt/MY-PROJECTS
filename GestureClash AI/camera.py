
import cv2
import numpy as np
import tensorflow as tf
from pathlib import Path

# Load trained CNN model
model_path = Path(__file__).resolve().parent / "gesture_model.keras"
model = tf.keras.models.load_model(model_path, compile=False)

# Class labels
class_names = ["paper", "rock", "scissors"]

# Open webcam
cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("Error: Camera could not be opened.")
    exit()

while True:

    # Capture camera frame
    ret, frame = cap.read()

    if not ret:
        break

    # Mirror camera
    frame = cv2.flip(frame, 1)

    # Region of Interest (ROI)
    roi = frame[50:300, 50:300]

    # Image preprocessing
    img = cv2.resize(roi, (128, 128))
    img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    img = img.astype("float32") / 255.0
    img = np.expand_dims(img, axis=0)

    # CNN prediction
    prediction = model(img, training=False).numpy()[0]
    print(dict(zip(class_names, prediction)))

    label = class_names[np.argmax(prediction)]
    confidence = np.max(prediction) * 100

    # Draw detection box
    cv2.rectangle(
        frame, (50, 50), (300, 300),
        (0, 255, 0), 2
    )

    # Display prediction
    cv2.putText(
        frame,
        f"{label.upper()} : {confidence:.2f}%",
        (50, 35),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        (0, 255, 0),
        2
    )

    # Display instructions
    cv2.putText(
        frame,
        "Place your hand inside the box",
        (50, 330),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.6,
        (255, 255, 255),
        2
    )

    # Show live camera
    cv2.imshow("Model Input", roi)
    cv2.imshow("GestureClash AI", frame)

    # Press Q to exit
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

# Release resources
cap.release()
cv2.destroyAllWindows()
