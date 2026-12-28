#include <Arduino.h>

// Historical sketch pasted by the user; not verified as the final working acquisition firmware.
const int SENSOR_PIN = 0;
const int INITIAL_THRESHOLD = 3443;
const unsigned long SAMPLE_INTERVAL_MS = 50;
int threshold = INITIAL_THRESHOLD;
bool recording = false;
unsigned long trialId = 0;
unsigned long sampleId = 0;
unsigned long startTime = 0;
unsigned long lastSampleTime = 0;
String commandBuffer = "";

void printMenu() {
  Serial.println();
  Serial.println("========================================");
  Serial.println("B09 - FINAL PROTOTYPE VALIDATION");
  Serial.println("DFRobot Beetle ESP32-C3");
  Serial.print("Current threshold: ");
  Serial.println(threshold);
  Serial.println("ADC resolution: 12 bit");
  Serial.println("Sampling frequency: 20 Hz");
  Serial.println("----------------------------------------");
  Serial.println("+ : Start recording");
  Serial.println("- : Stop recording");
  Serial.println("Number (0-4095): Set new threshold");
  Serial.println("s : Display current threshold");
  Serial.println("? : Display instructions");
  Serial.println("----------------------------------------");
  Serial.println("OPEN: ADC < threshold");
  Serial.println("CLOSED: ADC >= threshold");
  Serial.println("Start and finish with the box CLOSED.");
  Serial.println("Save the complete output after each trial.");
  Serial.println("========================================");
  Serial.println("READY");
}
void startRecording() {
  if (recording) return;
  trialId++;
  sampleId = 0;
  Serial.print("START,");
  Serial.print(trialId);
  Serial.print(",");
  Serial.println(threshold);
  Serial.println("RAW,trial_id,sample_id,elapsed_ms,threshold,adc,state");
  startTime = millis();
  lastSampleTime = startTime - SAMPLE_INTERVAL_MS;
  recording = true;
}
void stopRecording() {
  if (!recording) return;
  recording = false;
  Serial.print("STOP,");
  Serial.print(trialId);
  Serial.print(",");
  Serial.print(sampleId);
  Serial.print(",");
  Serial.println(millis() - startTime);
  Serial.println("Recording stopped.");
  Serial.println("Save the output.");
  Serial.println("Send + to start another trial.");
  Serial.println("Enter a number to change threshold.");
}
void processCommand(String cmd) {
  cmd.trim();
  cmd.toLowerCase();
  if (cmd.length() == 0) return;
  if (cmd == "+") { startRecording(); return; }
  if (cmd == "-") { stopRecording(); return; }
  if (recording) { Serial.println("ERROR: Stop recording first."); return; }
  if (cmd == "s") {
    Serial.print("Current threshold: "); Serial.println(threshold);
  } else if (cmd == "?") { printMenu(); }
  else {
    bool validNumber = true;
    for (unsigned int i = 0; i < cmd.length(); i++) {
      if (!isDigit(cmd[i])) { validNumber = false; break; }
    }
    if (validNumber && cmd.length() <= 4) {
      long newThreshold = cmd.toInt();
      if (newThreshold >= 0 && newThreshold <= 4095) {
        threshold = (int)newThreshold;
        Serial.print("THRESHOLD,"); Serial.println(threshold);
        Serial.print("Threshold updated to: "); Serial.println(threshold);
        Serial.println("Send + to start recording.");
      } else Serial.println("ERROR: Threshold must be 0-4095.");
    } else {
      Serial.println("ERROR: Invalid command.");
      Serial.println("Send ? for instructions.");
    }
  }
}
void handleSerial() {
  while (Serial.available() > 0) {
    char c = Serial.read();
    if (c == '\n' || c == '\r') {
      if (commandBuffer.length() > 0) { processCommand(commandBuffer); commandBuffer = ""; }
    } else commandBuffer += c;
  }
}
void recordSample() {
  unsigned long now = millis();
  if (now - lastSampleTime < SAMPLE_INTERVAL_MS) return;
  lastSampleTime = now;
  int adc = analogRead(SENSOR_PIN);
  bool isOpen = adc < threshold;
  Serial.print("RAW,"); Serial.print(trialId); Serial.print(",");
  Serial.print(sampleId); Serial.print(","); Serial.print(now - startTime); Serial.print(",");
  Serial.print(threshold); Serial.print(","); Serial.print(adc); Serial.print(",");
  Serial.println(isOpen ? "OPEN" : "CLOSED");
  sampleId++;
}
void setup() {
  Serial.begin(115200);
  pinMode(SENSOR_PIN, INPUT);
  analogReadResolution(12);
  analogSetPinAttenuation(SENSOR_PIN, ADC_11db);
  while (!Serial) delay(10);
  delay(500);
  printMenu();
}
void loop() {
  handleSerial();
  if (recording) recordSample();
}
