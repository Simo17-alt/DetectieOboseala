import csv
import os
from datetime import datetime

# verific ca folderul "data" este
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LOG_FOLDER = os.path.join(BASE_DIR, "data")
if not os.path.exists(LOG_FOLDER):
    os.makedirs(LOG_FOLDER)

# nume fisier
LOG_FILE = os.path.join(LOG_FOLDER, "raport_oboseala.csv")

# cap de tabel
if not os.path.exists(LOG_FILE):
    with open(LOG_FILE, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["Data", "Ora", "Nivel_EAR", "Nivel_MAR", "Procent_Oboseala", "Stare_Detectata"])

def log_fatigue(ear, mar, percent, status_text):
    """Functia care primeste datele si le scrie in excel"""
    try:
        now = datetime.now()
        date_str = now.strftime("%Y-%m-%d")
        time_str = now.strftime("%H:%M:%S")
        
        with open(LOG_FILE, "a", newline="") as f:
            writer = csv.writer(f)
            writer.writerow([
                date_str, 
                time_str, 
                f"{ear:.4f}", 
                f"{mar:.4f}", 
                f"{percent}%", 
                status_text
            ])
    except Exception as e:
        print(f"Eroare Excel: {e}")