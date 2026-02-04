# Sistem de detectie a oboselii si atentiei

## Descriere
Acest proiect reprezintă o aplicație software destinată monitorizării stării de vigilență a utilizatorilor în timp real. Sistemul utilizează tehnici de procesare a imaginilor și inteligență artificială pentru a analiza trăsăturile faciale și a detecta semnele de somnolență sau lipsă de concentrare.

Arhitectura proiectului permite utilizarea sa în orice domeniu care necesită atenție și odihnă.

## Principiul de functionare
Aplicația preia fluxul video de la camera web și utilizează biblioteca MediaPipe pentru a mapa puncte cheie pe fața utilizatorului (Face Mesh). Pe baza acestor puncte, se calculează doi indici biometrici esențiali:

1.  **EAR (Eye Aspect Ratio):** Analizează deschiderea ochilor. Scăderea valorii sub un anumit prag indică închiderea ochilor (clipit prelungit sau somn).
2.  **MAR (Mouth Aspect Ratio):** Analizează deschiderea gurii pentru a detecta căscatul.

Aplicatia include un algoritm care filtrează clipitul natural (orice inchidere a ochiului mai scurtă de 0.3 secunde este considerată clipit și ignorata), declanșând alerta doar în cazul detectării stărilor reale de oboseală.

## Funcționalități
* Monitorizare video în timp real.
* Vizualizare grafica a datelor (EAR și MAR) printr-o interfață web.
* Calcularea unui scor procentual de oboseală care tine cont de istoric.
* Salvarea automată a dovezilor foto în momentul detectării oboselii critice.
* Exportarea datelor statistice într-un fișier CSV (`raport_oboseala.csv`) pentru analiză ulterioară.

## Tehnologii Utilizate
* **Limbaj:** Python
* **Biblioteci:** OpenCV, MediaPipe, NumPy
* **Web Framework:** Flask
* **Frontend:** HTML, CSS, JavaScript (Chart.js)

## Instrucțiuni de Instalare și Rulare

## 1. Cerință
Pentru a-l utiliza este necesar sa fie Python instalat. Bibliotecile necesare se pot instala folosind comanda:

```bash
pip install opencv-python mediapipe flask numpy
```

## 2. Rularea aplicatiei

Pentru a rula aplicatia deschideti un terminal in folderul proiectului si rulati comanda
```bash
python app.py
```

## 3. Utilizare

Dupa pornirea serverului, deschideti un browser si accesati adresa:

```bash
http://127.0.0.1:5000
```


