import os
import time
import serial
import numpy as np
import cv2
import pygame
import live2d

# 1. Configurar Puerto Serial (Ajusta tu COM)
try:
    ser = serial.Serial('COM3', 921600, timeout=1)
    print("ESP32 Conectado.")
except:
    print("Error al abrir puerto serial.")
    exit()

# 2. Inicializar el entorno de Live2D y Pygame
pygame.init()
# Renderizamos internamente a una resolución baja pero proporcional, ej: 256x256
SCREEN_WIDTH, SCREEN_HEIGHT = 256, 256
pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.OPENGL | pygame.DOUBLEBUF | pygame.HIDDEN)

live2d.init()

# 3. Cargar el modelo de Miku
# Cambia esta ruta por la carpeta real de tu modelo de Miku
MODEL_DIR = r"C:\Users\leona\Desktop\ArchivosGenerales\SimulationsVirals\MikuEnUnaTFT\miku_vts"
MODEL_JSON = "21miku_normal_3.0_f_t04.model3.json" # El nombre de tu archivo json

model = live2d.LAppModel()
model.LoadModelJson(os.path.join(MODEL_DIR, MODEL_JSON))
model.Resize(SCREEN_WIDTH, SCREEN_HEIGHT)

# Función para pasar de la textura OpenGL (RGBA) al formato RGB565 de la TFT
def process_frame_to_rgb565(gl_buffer):
    # Convertir el buffer crudo de OpenGL a un array de numpy
    img = np.frombuffer(gl_buffer, dtype=np.uint8).reshape(SCREEN_HEIGHT, SCREEN_WIDTH, 4)
    
    # Invertir en el eje Y (OpenGL renderiza de cabeza) y quitar el canal Alpha (transparencia)
    img = cv2.flip(img, 0)
    img_rgb = cv2.cvtColor(img, cv2.COLOR_RGBA2RGB)
    
    # Redimensionar al tamaño de la pantalla TFT (128x160)
    # Si Miku se deforma, puedes rellenar con negro (padding) en vez de estirar
    img_resized = cv2.resize(img_rgb, (128, 160))
    
    # Conversión matemática a RGB565 (16 bits)
    r = (img_resized[:, :, 0] >> 3).astype(np.uint16)
    g = (img_resized[:, :, 1] >> 2).astype(np.uint16)
    b = (img_resized[:, :, 2] >> 3).astype(np.uint16)
    rgb565 = (r << 11) | (g << 5) | b
    
    return rgb565.flatten().tobytes()

print("SDK Live2D iniciado. Transmitiendo a Miku...")
clock = pygame.time.Clock()
start_time = time.time()

try:
    while True:
        # Controlar ciclo de eventos de Pygame
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                break
        
        # Limpiar pantalla (Fondo negro)
        live2d.clear(0.0, 0.0, 0.0, 1.0)
        
        # --- ANIMACIÓN MEDIANTE EL SDK ---
        # Ejemplo: Hacer que la cabeza se mueva de lado a lado automáticamente usando un seno
        t = time.time() - start_time
        angulo_cabeza = np.sin(t * 2) * 30 # Oscila entre -30 y 30 grados
        
        # "ParamAngleX" controla la rotación horizontal de la cabeza en Live2D
        model.SetParameterValue("ParamAngleX", angulo_cabeza, 1.0) 
        
        # Forzar el parpadeo automático del SDK si el modelo lo tiene configurado
        model.Update()
        model.Draw()
        
        # --- CAPTURA DEL BUFFER DE RENDERIZADO ---
        # Leemos los píxeles directamente de la memoria gráfica (VRAM)
        gl_buffer = pygame.image.tostring(pygame.display.get_surface(), "RGBA")
        
        # Procesar a RGB565
        bytes_to_send = process_frame_to_rgb565(gl_buffer)
        
        # --- ENVIAR AL ESP32 ---
        ser.write(b'\x02') # Cabecera de sincronización
        ser.write(bytes_to_send)
        
        pygame.display.flip()
        clock.tick(30) # Clavar el renderizado a 30 FPS

except KeyboardInterrupt:
    print("Deteniendo...")

ser.close()
live2d.dispose()
pygame.quit()