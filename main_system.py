import cv2
import serial
import time

# =========================================
# SERIAL CONNECTION
# =========================================

ser = serial.Serial('COM3', 115200, timeout=1)

time.sleep(2)

# =========================================
# CAMERA
# =========================================

cap = cv2.VideoCapture(0)

cap.set(3, 640)
cap.set(4, 480)

print("Camera Started")

# =========================================
# FACE DETECTOR
# =========================================

face_cascade = cv2.CascadeClassifier(
    cv2.data.haarcascades +
    'haarcascade_frontalface_default.xml'
)

# =========================================
# EYE DETECTOR
# =========================================

eye_cascade = cv2.CascadeClassifier(
    cv2.data.haarcascades +
    'haarcascade_eye.xml'
)

# =========================================
# VARIABLES
# =========================================

last_state = ""

eyes_closed_start = None

# =========================================
# MAIN LOOP
# =========================================

while True:

    success, frame = cap.read()

    if not success:
        break

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    # =====================================
    # FACE DETECTION
    # =====================================

    faces = face_cascade.detectMultiScale(
        gray,
        scaleFactor=1.3,
        minNeighbors=5
    )

    face_detected = False
    eyes_open = False

    # =====================================
    # PROCESS FACE
    # =====================================

    for (x, y, w, h) in faces:

        face_detected = True

        cv2.rectangle(
            frame,
            (x, y),
            (x+w, y+h),
            (255, 0, 0),
            2
        )

        roi_gray = gray[y:y+h, x:x+w]
        roi_color = frame[y:y+h, x:x+w]

        # =================================
        # EYE DETECTION
        # =================================

        eyes = eye_cascade.detectMultiScale(
            roi_gray,
            scaleFactor=1.1,
            minNeighbors=8,
            minSize=(25, 25)
        )

        if len(eyes) >= 2:
            eyes_open = True

        # DRAW EYES
        for (ex, ey, ew, eh) in eyes:

            cv2.rectangle(
                roi_color,
                (ex, ey),
                (ex+ew, ey+eh),
                (0, 255, 0),
                2
            )

    # =====================================
    # STATE LOGIC
    # =====================================

    # -------------------------------------
    # ACTIVE
    # -------------------------------------

    if face_detected and eyes_open:

        state = "ACTIVE"

        color = (0, 255, 0)

        command = b'A'

        eyes_closed_start = None

    # -------------------------------------
    # EYES CLOSED
    # -------------------------------------

    elif face_detected and not eyes_open:

        # Start timer
        if eyes_closed_start is None:
            eyes_closed_start = time.time()

        closed_time = time.time() - eyes_closed_start

        # ORANGE after 2 sec
        if closed_time < 5:

            state = "DROWSY"

            color = (0, 255, 255)

            command = b'D'

        # RED after 5 sec
        else:

            state = "SLEEPING"

            color = (0, 0, 255)

            command = b'S'

    # -------------------------------------
    # NO FACE
    # -------------------------------------

    else:

        state = "NO FACE"

        color = (100, 100, 255)

        command = b'S'

        eyes_closed_start = None

    # =====================================
    # SEND ONLY IF STATE CHANGED
    # =====================================

    if state != last_state:

        ser.write(command)

        print("STATE:", state)

        last_state = state

    # =====================================
    # DISPLAY TEXT
    # =====================================

    cv2.putText(
        frame,
        f"STATE: {state}",
        (20, 40),
        cv2.FONT_HERSHEY_SIMPLEX,
        1,
        color,
        2
    )

    # =====================================
    # SHOW WINDOW
    # =====================================

    cv2.imshow(
        "AI Drowsiness Detection System",
        frame
    )

    # =====================================
    # EXIT
    # =====================================

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# =========================================
# CLEANUP
# =========================================

cap.release()

cv2.destroyAllWindows()

ser.close()