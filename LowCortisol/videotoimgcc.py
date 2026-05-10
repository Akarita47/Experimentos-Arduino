import cv2
import numpy as np

# Configuración
video_path = r'C:\Users\leona\Downloads\videoplayback.mp4' # Tu ruta con la 'r'
output_file = 'video_data.h'
width, height = 128, 64
segundos_deseados = 10
fps = 30
max_frames = segundos_deseados * fps # Total: 300 frames

cap = cv2.VideoCapture(video_path)
f = open(output_file, 'w')
f.write("const unsigned char video_data[] PROGMEM = {\n")

frame_count = 0

while cap.isOpened() and frame_count < max_frames:
    ret, frame = cap.read()
    if not ret: break
    
    # 1. Grises y redimensionar
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    resized = cv2.resize(gray, (width, height))
    
    # 2. Binarizar (Blanco y Negro puro)
    _, binary = cv2.threshold(resized, 127, 255, cv2.THRESH_BINARY)
    
    # 3. Convertir a formato de bits (SSD1306/SH1106)
    # Este formato agrupa 8 píxeles verticales en 1 byte
    # ... (carga el video y redimensiona a 128x64 como antes) ...

    # Formato Adafruit: Cada byte contiene 8 píxeles HORIZONTALES
    for y in range(height):
        for x in range(0, width, 8):
            byte = 0
            for bit in range(8):
                # Si el píxel es blanco (>127), ponemos un 1 en ese bit
                if binary[y, x + bit] > 0:
                    # Adafruit usa Big Endian para los bits (el primer píxel es el bit más significativo)
                    byte |= (128 >> bit) 
            f.write(f"0x{byte:02X}, ")
        f.write("\n")

# ... (cierra el archivo) ...
    frame_count += 1
    if frame_count % 30 == 0:
        print(f"Procesado segundo: {frame_count // 30}")

f.write("};")
f.close()
cap.release()
print(f"¡Listo! Se guardaron {frame_count} frames en {output_file}")