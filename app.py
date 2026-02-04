from flask import Flask, render_template, Response, jsonify
from camera import VideoCamera
import os
import csv

app = Flask(__name__)

# ruta principala
@app.route('/')
def index():
    return render_template('index.html')

# generare video
def gen(camera):
    while True:
        frame = camera.get_frame()
        if frame:
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n\r\n')

@app.route('/video_feed')
def video_feed():
    return Response(gen(VideoCamera()),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

# ruta statistici
@app.route('/statistics')
def statistics():
    return render_template('statistics.html')

# ruta date grafic
@app.route('/history')
def history():
    data = []
    try:
        # cautare fisier
        log_path = os.path.join(os.path.dirname(__file__), "data", "raport_oboseala.csv")
        
        if os.path.exists(log_path):
            with open(log_path, "r") as f:
                reader = csv.reader(f)
                next(reader, None) 
                rows = list(reader)
                last_rows = rows[-50:] 

                for row in last_rows:
                    if len(row) >= 6:  
                        percent_str = row[4].replace("%", "")
                        percent_val = int(percent_str) if percent_str.isdigit() else 0
                        
                        status_val = 0
                        if percent_val > 80: status_val = 2     # critic
                        elif percent_val > 40: status_val = 1   # atentie
                        
                        data.append({
                            "time": row[1],
                            "ear": float(row[2]),
                            "mar": float(row[3]),
                            "status": status_val
                        })
    except Exception as e:
        print(f"Eroare citire istoric: {e}")
        pass
    return jsonify(data)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)