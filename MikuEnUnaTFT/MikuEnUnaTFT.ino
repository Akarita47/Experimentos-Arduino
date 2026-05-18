#include <TFT_eSPI.h> 
TFT_eSPI tft = TFT_eSPI(); 

uint16_t frameBuffer[128 * 160]; // Buffer para guardar el frame de Miku

void setup() {
  Serial.begin(921600); // Misma velocidad que en Python
  tft.init();
  tft.setRotation(1); // Ajusta según cómo orientes la pantalla
}

void loop() {
  if (Serial.available() > 0) {
    // Validar el marcador de inicio para no desfasar los colores
    if (Serial.read() == 0x02) { 
      // Leemos los 40960 bytes y los metemos al buffer
      Serial.readBytes((char*)frameBuffer, sizeof(frameBuffer));
      
      // Pintamos todo el bloque de golpe en la pantalla
      tft.pushImage(0, 0, 128, 160, frameBuffer);
    }
  }
}