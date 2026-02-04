import cv2
import time
import os
import numpy as np
import mediapipe as mp
from datetime import datetime
from collections import deque
from data_logger import log_fatigue

# configurez mediapipe
mp_face_mesh = mp.solutions.face_mesh
face_mesh = mp_face_mesh.FaceMesh(
    max_num_faces=1,
    refine_landmarks=True,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)

# constante
LEFT_EYE = [362, 385, 387, 263, 373, 380]
RIGHT_EYE = [33, 160, 158, 133, 153, 144]
MOUTH_INDICES = [13, 14, 61, 291] 

# functiile matematice
def euclidean_distance(p1, p2):
    return np.linalg.norm(p1 - p2)

def calculate_ear(landmarks, indices, w, h):
    coords = np.array([(landmarks[i].x * w, landmarks[i].y * h) for i in indices])
    v1 = euclidean_distance(coords[1], coords[5])
    v2 = euclidean_distance(coords[2], coords[4])
    h_dist = euclidean_distance(coords[0], coords[3])
    return (v1 + v2) / (2.0 * h_dist), coords

def calculate_mar(landmarks, indices, w, h):
    coords = np.array([(landmarks[i].x * w, landmarks[i].y * h) for i in indices])
    v_dist = euclidean_distance(coords[0], coords[1]) 
    h_dist = euclidean_distance(coords[2], coords[3]) 
    return v_dist / h_dist, coords

# clasa principala
class VideoCamera(object):
    def __init__(self):
        self.video = cv2.VideoCapture(0)
        self.last_log_time = time.time()
        
        self.fatigue_score = 0.0 
        self.closed_eyes_frames = 0 
        self.last_photo_time = 0 
        
        self.ear_history = deque(maxlen=5)
        self.mar_history = deque(maxlen=5)

        if not os.path.exists('alert_photos'):
            os.makedirs('alert_photos')

    def __del__(self):
        self.video.release()

    def get_frame(self):
        success, frame = self.video.read()
        if not success:
            return None

        frame = cv2.flip(frame, 1)
        clean_frame = frame.copy()
        h, w, _ = frame.shape
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        try:
            results = face_mesh.process(rgb_frame)
            
            # valori pentru cand nu se detecteaza fata
            avg_ear = 0.0
            avg_mar = 0.0
            graph_ear = 0.0 
            
            status_text = "FATA NEDETECTATA"
            text_color = (128, 128, 128) 
            eye_draw_color = (0, 255, 0)
            
            # caz cand fata este in cadru
            if results.multi_face_landmarks:
                for face_landmarks in results.multi_face_landmarks:
                    lm = face_landmarks.landmark
                    
                    # calcule matematice
                    left_ear, l_coords = calculate_ear(lm, LEFT_EYE, w, h)
                    right_ear, r_coords = calculate_ear(lm, RIGHT_EYE, w, h)
                    instant_ear = (left_ear + right_ear) / 2.0
                    instant_mar, m_coords = calculate_mar(lm, MOUTH_INDICES, w, h)
                    
                    self.ear_history.append(instant_ear)
                    self.mar_history.append(instant_mar)
                    
                    avg_ear = sum(self.ear_history) / len(self.ear_history)
                    avg_mar = sum(self.mar_history) / len(self.mar_history)

                    # logica oboseala
                    is_yawning = False 

                    # 1. ochi clipire
                    if avg_ear < 0.22: 
                        self.closed_eyes_frames += 1
                        eye_draw_color = (0, 255, 255) 
                        if self.closed_eyes_frames > 8: 
                            self.fatigue_score += 4.0 
                            eye_draw_color = (0, 0, 255) 
                            graph_ear = 0.05 
                        else:
                            graph_ear = 0.15 
                    else:
                        self.closed_eyes_frames = 0 
                        graph_ear = avg_ear
                        eye_draw_color = (0, 255, 0)

                    # 2. gura cascat
                    if avg_mar > 0.60: 
                        self.fatigue_score += 2.0 
                        is_yawning = True
                    elif avg_mar > 0.50: 
                        self.fatigue_score += 1.0 
                        is_yawning = True

                    # 3. recuperare
                    if avg_ear >= 0.22 and not is_yawning:
                        self.fatigue_score -= 0.15
                    
                    # normal
                    status_text = "Monitorizare..."
                    text_color = (0, 255, 0)
                    
                    # desenare pe fata
                    cv2.polylines(frame, [l_coords.astype(int)], True, eye_draw_color, 1)
                    cv2.polylines(frame, [r_coords.astype(int)], True, eye_draw_color, 1)
                    if avg_mar > 0.5:
                        mp_coords = m_coords.astype(int)
                        cv2.line(frame, tuple(mp_coords[0]), tuple(mp_coords[1]), (0, 165, 255), 2)
                        cv2.line(frame, tuple(mp_coords[2]), tuple(mp_coords[3]), (0, 165, 255), 2)
            
            # cand nu este fata in cadru
            else:
                # scadere oboseala cand nu e nimeni in cadru
                self.ear_history.clear()
                self.mar_history.clear()
                self.fatigue_score -= 0.5 
                graph_ear = 0.0 # grafic la 0
                avg_mar = 0.0

            # calcule comune
            self.fatigue_score = max(0.0, min(100.0, self.fatigue_score))
            fatigue_percent = int(self.fatigue_score)

            # status text
            if results.multi_face_landmarks:
                if fatigue_percent > 85:
                    status_text = "OBOSEALA CRITICA!"
                    text_color = (0, 0, 255)
                elif fatigue_percent > 40:
                    status_text = "Stare: Somnolenta" 
                    text_color = (0, 255, 255) 
                elif avg_mar > 0.60:
                    status_text = "CASCAT DETECTAT"
                    text_color = (0, 165, 255)

            # salvare poze
            if results.multi_face_landmarks and fatigue_percent > 90:
                current_time = time.time()
                if current_time - self.last_photo_time > 10.0:
                    timestamp_str = datetime.now().strftime("%Y%m%d_%H%M%S")
                    filename = f"alert_photos/ALERTA_{timestamp_str}.jpg"
                    cv2.imwrite(filename, clean_frame)
                    print(f"Poza salvata: {filename}")
                    self.last_photo_time = current_time

            # interfata vizuala
            cv2.rectangle(frame, (0, 0), (640, 90), (0, 0, 0), -1) 
            
            bar_color = (0, 255, 0)
            if fatigue_percent > 40: bar_color = (0, 255, 255)
            if fatigue_percent > 80: bar_color = (0, 0, 255)
            if status_text == "FATA NEDETECTATA": bar_color = (128, 128, 128)

            bar_width = int((fatigue_percent / 100) * 200)
            cv2.rectangle(frame, (420, 40), (420 + bar_width, 60), bar_color, -1)
            cv2.rectangle(frame, (420, 40), (620, 60), (255, 255, 255), 2)
            
            cv2.putText(frame, f"EAR: {avg_ear:.2f}", (20, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            cv2.putText(frame, f"MAR: {avg_mar:.2f}", (20, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            cv2.putText(frame, f"Oboseala: {fatigue_percent}%", (200, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, bar_color, 2)
            cv2.putText(frame, f"{status_text}", (200, 70), cv2.FONT_HERSHEY_SIMPLEX, 0.8, text_color, 2)
            
            frame_resized = cv2.resize(frame, (640, 480))
            
            # exportarea datelor
            current_time = time.time()
            if current_time - self.last_log_time > 5.0: 
                log_fatigue(graph_ear, avg_mar, fatigue_percent, status_text)
                self.last_log_time = current_time

            ret, buffer = cv2.imencode('.jpg', frame_resized)
            return buffer.tobytes()

        except Exception as e:
            print(f"Eroare procesare: {e}")
            return None