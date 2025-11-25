Este proyecto detecta personas en tiempo real mediante
la cámara del computador o un dispositivo móvil conectado por IP.
Incluye un contador automático que registra el número de personas
detectadas dentro de una zona específica del video.

Instalación
1. Instala las dependencias:
   pip install -r requirements.txt

2. Ejecuta el servidor Flask:
   python app.py

Uso con cámara del teléfono (Android)
Puedes utilizar la app "IP Webcam" en Android para transmitir video al servidor Flask.

1. Descarga "IP Webcam" desde Google Play.
2. Ábrela y desplázate hasta el final.
3. Toca "Iniciar servidor" o "Start server".
4. La app mostrará una dirección, por ejemplo:
   http://192.168.1.42:8080
5. Flask requiere la URL de video:
   http://192.168.1.42:8080/video

Luego, en la interfaz web del proyecto,
pega esa dirección en el campo correspondiente
y presiona "Usar cámara del teléfono".

Uso con cámara del computador
Simplemente haz clic en "Usar cámara de la PC" 
para activar la cámara integrada o conectada al equipo.

Requisitos
- Python 3.9 o superior
- Flask
- OpenCV
- supervision
- ultralytics