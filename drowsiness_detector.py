# drowsiness_detector.py - FINAL QAYTA ISHLANGAN VERSYA (Vizual/Audio darhol o'chadi)

import cv2
import time
import mediapipe as mp
import numpy as np
from playsound import playsound
from scipy.spatial import distance as dist

# === Parametrlar ===
EYE_AR_THRESH = 0.25
EYE_AR_CONSEC_FRAMES = 90      # 3 sekund ko'z yumilsa → charchoq
RECOVERY_FRAMES = 300          # 10s ko'z ochiq → charchoq reset
ALARM_INTERVAL_FRAMES = 90     # 3s interval bilan signal
SAFETY_MESSAGE_FRAMES = 150    # 5s dan keyin xavfsizlik xabari

# === Holat o'zgaruvchilari ===
COUNTER = 0                    # hozirgi yumilish davomiyligi
WAKE_FRAMES = 0                # Ko'z ochiq turgan vaqt (10s tiklanish uchun)
DROWSINESS_TIMER = 0           # Charchoq aktiv bo'lgan umumiy kadrlar soni
DROWSINESS_ACTIVE = False      # Tizim to'liq tiklanmagan (10s kutish) flagi
VISUAL_ALARM_ON = False        # YANGI: Hozirda vizual/audio signal faolmi?
ALARM_FILE = "alarm.mp3"

# === EAR (Eye Aspect Ratio) ===
def eye_aspect_ratio(eye):
    A = dist.euclidean(eye[1], eye[5])
    B = dist.euclidean(eye[2], eye[4])
    C = dist.euclidean(eye[0], eye[3])
    return (A + B) / (2.0 * C)

# === MediaPipe ===
mp_face_mesh = mp.solutions.face_mesh
face_mesh = mp_face_mesh.FaceMesh(
    max_num_faces=1,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5)

LEFT_EYE = [362, 385, 387, 263, 373, 380]
RIGHT_EYE = [33, 160, 158, 133, 153, 144]

# === Kamera ===
cap = cv2.VideoCapture(0)
time.sleep(1.0)
if not cap.isOpened():
    print("XATO: Kamera ochilmadi.")
    exit()

print("[INFO] Dastur ishga tushirildi. Chiqish uchun 'q' bosing.")

while True:
    ret, frame = cap.read()
    if not ret: 
        break

    frame = cv2.flip(frame, 1)
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = face_mesh.process(rgb_frame)
    ear = 0

    if DROWSINESS_ACTIVE:
        DROWSINESS_TIMER += 1 
    
    if results.multi_face_landmarks:
        landmarks = results.multi_face_landmarks[0].landmark
        h, w, c = frame.shape
        points = [(int(l.x * w), int(l.y * h)) for l in landmarks]
        
        left_eye = np.array([points[i] for i in LEFT_EYE])
        right_eye = np.array([points[i] for i in RIGHT_EYE])

        cv2.drawContours(frame, [left_eye], -1, (0, 255, 0), 1)
        cv2.drawContours(frame, [right_eye], -1, (0, 255, 0), 1)

        left_ear = eye_aspect_ratio(left_eye)
        right_ear = eye_aspect_ratio(right_eye)
        ear = (left_ear + right_ear) / 2.0

        cv2.putText(frame, f"EAR: {ear:.2f}", (frame.shape[1]-150, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 0, 255), 2)

        # === ASOSIY MANTIQ: Ko'z yumilgan ===
        if ear < EYE_AR_THRESH:
            COUNTER += 1
            WAKE_FRAMES = 0 
            
            # Agar 3 sekund yumilsa → charchoq faollashtirish
            if COUNTER >= EYE_AR_CONSEC_FRAMES:
                # Birinchi marta charchoq aniqlansa, DROWSINESS_ACTIVE ni yoqamiz
                if not DROWSINESS_ACTIVE:
                    DROWSINESS_ACTIVE = True 
                
                # VISUAL/AUDIO signalni yoqish
                VISUAL_ALARM_ON = True 
                
        # === ASOSIY MANTIQ: Ko'z ochilgan ===
        else:
            # Ko'z ochilganda VISUAL/AUDIO ogohlantirishni o'chirish
            VISUAL_ALARM_ON = False
            
            # Agar DROWSINESS_ACTIVE hali False bo'lmasa (10s kutish davri)
            if DROWSINESS_ACTIVE:
                WAKE_FRAMES += 1
                
                # 10 sekund uyg'oq turganini tekshirish
                if WAKE_FRAMES >= RECOVERY_FRAMES:
                    # To'liq tiklanish - barcha sanagichlarni tozalash
                    DROWSINESS_ACTIVE = False
                    DROWSINESS_TIMER = 0
                    WAKE_FRAMES = 0
                    COUNTER = 0
                    print("[INFO] Charchoq holati to'liq tiklandi (10s o'tdi).")
            
            # Agar charchoq hali aktiv emas bo'lsa, COUNTER ni tozalaymiz
            elif not DROWSINESS_ACTIVE:
                 COUNTER = 0

    # === Charchoq bo'lsa ogohlantirishlar (Endi VISUAL_ALARM_ON ga bog'liq) ===
    if VISUAL_ALARM_ON:
        # Vizual ogohlantirish (faqat yumilganida yoki darhol keyin)
        cv2.putText(frame, "!!! CHARCHOQ ANIQLANDI !!!", (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
        
        # Ovozli Signalni Takrorlash Mantiqi (Faqat VISUAL_ALARM_ON bo'lsa)
        if DROWSINESS_TIMER > 0 and DROWSINESS_TIMER % ALARM_INTERVAL_FRAMES == 0:
            try:
                playsound(ALARM_FILE, False)
            except Exception as e:
                pass
        
        # 5 sekunddan keyin xavfsizlik xabari
        if DROWSINESS_TIMER >= SAFETY_MESSAGE_FRAMES:
            cv2.putText(frame, "AVTOMASHINANI TO'XTATING!", (10, 70),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)

    # === Holat ko'rsatkichlari ===
    status_color = (0, 0, 255) if DROWSINESS_ACTIVE else (0, 255, 0)
    status_text = "CHARCHOQ AKTIV (10s kutish)" if DROWSINESS_ACTIVE else "NORMAL"
    
    cv2.putText(frame, f"Holat: {status_text}", (10, frame.shape[0]-70),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, status_color, 2)
    
    # Ko'rsatkichlar faqat charchoq aktiv bo'lsa (10s davrida)
    if DROWSINESS_ACTIVE:
        cv2.putText(frame, f"Charchoq aktiv: {DROWSINESS_TIMER/30:.1f}s", (10, frame.shape[0]-45),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        cv2.putText(frame, f"Uyg'oq tiklanish: {WAKE_FRAMES/30:.1f}s / 10s", (10, frame.shape[0]-25),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)

    cv2.imshow("Haydovchi Charchog'ini Aniqlash", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
print("[INFO] Dastur to'xtatildi.")