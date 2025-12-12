
const int potPin = 32;   // ADC input
int potValue = 0;

void setup() {
  Serial.begin(460800);
  delay(500);
  Serial.println("ESP32 ADC Streaming Ready");
}

void loop() {
  // Read ADC value (0–4095)
  potValue = analogRead(potPin);

  // Output in required format for Python scripts:
  // Raw:<value>
  Serial.print("Raw:");
  Serial.println(potValue);

  // Sample rate control (adjust if needed)
  delay(2);  // ~500 Hz output
}