// --- Strain Gauge Serial Output for Python Compatibility ---
// Outputs:  SG:<raw_adc_value>

void setup() {
  Serial.begin(115200);     // Must match Python script
  delay(500);
}

void loop() {
  int sensorValue = analogRead(A1);    // Raw ADC reading
  // float voltage = sensorValue * (5.0 / 1023.0);  // If you ever want voltage

  // --- Output in format expected by Python script ---
  Serial.print("SG:");
  Serial.println(sensorValue);  

  delay(10);  // ~100 Hz sampling
}
