#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

// Tu archivo con el array de 10 segundos
#include "video_data.h"

#define SCREEN_WIDTH 128 
#define SCREEN_HEIGHT 64 

// Usamos los pines que te funcionaron
#define SDA_PIN 8
#define SCL_PIN 9

Adafruit_SSD1306 display(SCREEN_WIDTH, SCREEN_HEIGHT, &Wire, -1);

void setup() {
  Serial.begin(115200);
  
  // Iniciamos I2C con tus pines ganadores
  Wire.begin(SDA_PIN, SCL_PIN);
  
  // Iniciamos la pantalla
  if(!display.begin(SSD1306_SWITCHCAPVCC, 0x3C, false, false)) { 
    Serial.println(F("Error al iniciar video"));
    for(;;);
  }

  // Overclock del bus para que los 30fps no se vean lentos
  Wire.setClock(1000000); 
  
  display.clearDisplay();
  Serial.println(F("¡Reproduciendo video!"));
}

void loop() {
  int frameSize = 1024; // 128*64 / 8
  int totalFrames = 300; // 10 segundos a 30fps

  for(int i = 0; i < totalFrames; i++) {
    unsigned long tStart = millis();

    display.clearDisplay();
    display.drawBitmap(0, 0, video_data + (i * 1024), 128, 64, WHITE);
    display.display();

    // El yield es el "seguro de vida" del ESP32-S3
    yield(); 

    // Ajuste para clavar los ~30fps (33ms por frame)
    while(millis() - tStart < 33); 
  }

  Serial.println(F("Video terminado, reiniciando..."));
  delay(1000); 
}