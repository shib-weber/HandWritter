import cv2
import numpy as np
from hand_tracker import HandDetector

# Screen Resolution
WIDTH, HEIGHT = 1280, 720
cap = cv2.VideoCapture(0)
cap.set(3, WIDTH)
cap.set(4, HEIGHT)

detector = HandDetector()
img_canvas = np.zeros((HEIGHT, WIDTH, 3), np.uint8)
xp, yp = 0, 0

while True:
    success, img = cap.read()
    img = cv2.flip(img, 1)

    img = detector.find_hands(img)
    lm_list = detector.get_position(img)

    if len(lm_list) != 0:
        x1, y1 = lm_list[8][1:] # Index finger tip
        fingers = detector.fingers_up(lm_list)
        up_count = fingers.count(1)

        # 1 Finger: DRAWING MODE
        if up_count == 1 and fingers[1] == 1:
            cv2.circle(img, (x1, y1), 10, (255, 0, 255), cv2.FILLED)
            if xp == 0 and yp == 0:
                xp, yp = x1, y1
            cv2.line(img_canvas, (xp, yp), (x1, y1), (255, 0, 255), 15)
            xp, yp = x1, y1

        # 2 Fingers: SELECTION/MOVE MODE (Stop drawing)
        elif up_count == 2:
            xp, yp = 0, 0 
            cv2.putText(img, "Moving", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

        # 4 Fingers: ERASER MODE
        elif up_count >= 4:
            cv2.circle(img, (x1, y1), 50, (0, 0, 0), cv2.FILLED)
            cv2.line(img_canvas, (xp, yp), (x1, y1), (0, 0, 0), 100)
            xp, yp = x1, y1
        else:
            xp, yp = 0, 0

    # Overlay drawing on webcam feed
    img_gray = cv2.cvtColor(img_canvas, cv2.COLOR_BGR2GRAY)
    _, img_inv = cv2.threshold(img_gray, 50, 255, cv2.THRESH_BINARY_INV)
    img_inv = cv2.cvtColor(img_inv, cv2.COLOR_GRAY2BGR)
    img = cv2.bitwise_and(img, img_inv)
    img = cv2.bitwise_or(img, img_canvas)

    cv2.imshow("Virtual Painter", img)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()