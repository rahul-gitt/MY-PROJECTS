import cv2
import numpy as np
import tensorflow as tf
import random
import time
from pathlib import Path

# Load model
model_path = Path(__file__).parent / "gesture_model.keras"
model = tf.keras.models.load_model(model_path, compile=False)

class_names = ["paper", "rock", "scissors"]

# Scoreboard
player_score = 0
computer_score = 0
draws = 0

player_move = "-"
computer_move = "-"
result = "Press SPACE to play"

start_time = None

# Winner logic
def get_winner(player, computer):
    if player == computer:
        return "Draw"

    elif (
        (player == "rock" and computer == "scissors") or
        (player == "paper" and computer == "rock") or
        (player == "scissors" and computer == "paper")
    ):
        return "You Win"

    else:
        return "Computer Wins"


# Camera access
cap = cv2.VideoCapture(0)

if not cap.isOpened():
    raise RuntimeError("Camera could not be opened")

while True:

    ret, frame = cap.read()

    if not ret:
        break

    frame = cv2.flip(frame, 1)
    frame = cv2.resize(frame, (640, 480))

    # Hand detection region
    roi = frame[50:300, 50:300]

    # Countdown and prediction
    if start_time is not None:

        remaining = 3 - (time.time() - start_time)

        if remaining > 0:
            result = f"Get Ready: {int(np.ceil(remaining))}"

        else:
            img = cv2.resize(roi, (128, 128))
            img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            img = img.astype("float32") / 255.0
            img = np.expand_dims(img, axis=0)

            prediction = model(img, training=False).numpy()[0]

            player_move = class_names[np.argmax(prediction)]

            result = get_winner(player_move, computer_move)

            if result == "You Win":
                player_score += 1

            elif result == "Computer Wins":
                computer_score += 1

            else:
                draws += 1

            start_time = None

    # Hand box
    cv2.rectangle(frame, (50, 50), (300, 300),
                  (0, 255, 0), 2)

    # Display game information
    cv2.putText(frame, "GestureClash AI", (330, 40),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8,
                (0, 255, 255), 2)

    cv2.putText(frame, f"You: {player_move}", (330, 100),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7,
                (255, 255, 255), 2)

    visible_move = "?" if start_time is not None else computer_move

    cv2.putText(frame, f"AI: {visible_move}", (330, 150),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7,
                (255, 255, 255), 2)

    cv2.putText(frame, f"Your Score: {player_score}", (330, 210),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7,
                (0, 255, 0), 2)

    cv2.putText(frame, f"AI Score: {computer_score}", (330, 250),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7,
                (0, 100, 255), 2)

    cv2.putText(frame, f"Draws: {draws}", (330, 290),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7,
                (255, 255, 255), 2)

    cv2.putText(frame, result, (50, 370),
                cv2.FONT_HERSHEY_SIMPLEX, 1,
                (0, 255, 255), 2)

    cv2.putText(frame, "SPACE: Play | R: Reset | Q: Quit",
                (50, 450), cv2.FONT_HERSHEY_SIMPLEX,
                0.6, (255, 255, 255), 2)

    cv2.imshow("GestureClash AI", frame)

    key = cv2.waitKey(1) & 0xFF

    if key == ord(" ") and start_time is None:
        computer_move = random.choice(class_names)
        player_move = "-"
        start_time = time.time()

    elif key == ord("r"):
        player_score = 0
        computer_score = 0
        draws = 0
        player_move = "-"
        computer_move = "-"
        start_time = None
        result = "Press SPACE to play"

    elif key == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()