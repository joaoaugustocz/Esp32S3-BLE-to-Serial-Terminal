/*
  * Developer: Rupak Poddar
  * Wible Code Template for ESP32
  * Serial Monitor
*/

#include <Arduino.h>
#include "bluetooth_handler.h"



void setup() {
  Serial.begin(115200);
  delay(100);
  Serial.println("\n\nWible ESP32 Serial Monitor\n");

  setup_ble();
}

void loop() {
  // loop_ble();
  //Horario com o RTC:
  unsigned long currentTime = millis() / 1000; // Tempo em segundos desde o início
  unsigned long hours = (currentTime / 3600) % 24; // Cálculo das horas
  unsigned long minutes = (currentTime / 60) % 60; // Cálculo dos minutos
  unsigned long seconds = currentTime % 60; // Cálculo dos segundos 
  printBT("Ola mundo, horas: %d \t minutos: %d \t segundos: %d\n", hours, minutes, seconds);
  delay(100);
}

