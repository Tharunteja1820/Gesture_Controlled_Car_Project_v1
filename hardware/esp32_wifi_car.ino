/*
  =============================================================================
  AI GESTURE CONTROLLED CAR - ESP32 WI-FI FIRMWARE (UDP RECEIVER)
  =============================================================================
  Description:
    Creates a Wi-Fi Access Point (AP) on ESP32 ("GestureCar_WiFi")
    Listens on UDP Port 8888 for ASCII byte commands from Python PC software:
    - 'F' : Move Forward
    - 'B' : Move Backward
    - 'L' : Turn Left
    - 'R' : Turn Right
    - 'S' : Stop Motors

  Hardware Required:
    - ESP32 Development Board
    - L298N Motor Driver Module
    - DC Gear Motors + Battery Pack

  Pin Connections:
  --------------------------------------------------
  ESP32 GPIO Pin | L298N Driver Pin | Function
  --------------------------------------------------
  GPIO 16        | IN1              | Left Motor Dir A
  GPIO 17        | IN2              | Left Motor Dir B
  GPIO 18        | IN3              | Right Motor Dir A
  GPIO 19        | IN4              | Right Motor Dir B
  GPIO 25 (PWM)  | ENA              | Left Motor Speed
  GPIO 26 (PWM)  | ENB              | Right Motor Speed
  GND            | GND              | Common Ground
  --------------------------------------------------
*/

#include <WiFi.h>
#include <WiFiUdp.h>

// Wi-Fi Access Point Credentials
const char *ssid = "GestureCar_WiFi";
const char *password = "12345678";

// UDP Port setting
const int udpPort = 8888;
WiFiUDP udp;

// Motor Driver GPIO Pins
const int IN1 = 16;
const int IN2 = 17;
const int IN3 = 18;
const int IN4 = 19;
const int ENA = 25;
const int ENB = 26;

const int MOTOR_SPEED = 200; // Speed range: 0 to 255

void setup() {
  Serial.begin(115200);

  // Configure Motor Pins
  pinMode(IN1, OUTPUT);
  pinMode(IN2, OUTPUT);
  pinMode(IN3, OUTPUT);
  pinMode(IN4, OUTPUT);
  pinMode(ENA, OUTPUT);
  pinMode(ENB, OUTPUT);

  stopCar();

  // Initialize ESP32 Wi-Fi Access Point
  Serial.println("Starting Wi-Fi Access Point...");
  WiFi.softAP(ssid, password);
  IPAddress myIP = WiFi.softAPIP();
  Serial.print("AP IP Address: ");
  Serial.println(myIP); // Default is 192.168.4.1

  // Start UDP Listener
  udp.begin(udpPort);
  Serial.printf("UDP Server listening on port %d...\n", udpPort);
}

void loop() {
  int packetSize = udp.parsePacket();
  if (packetSize) {
    char command = (char)udp.read();
    Serial.printf("Received Wi-Fi Command: '%c'\n", command);

    switch (command) {
      case 'F':
        moveForward();
        break;
      case 'B':
        moveBackward();
        break;
      case 'L':
        turnLeft();
        break;
      case 'R':
        turnRight();
        break;
      case 'S':
        stopCar();
        break;
      default:
        break;
    }
  }
}

// MOTOR CONTROL FUNCTIONS
void moveForward() {
  analogWrite(ENA, MOTOR_SPEED);
  analogWrite(ENB, MOTOR_SPEED);
  digitalWrite(IN1, HIGH);
  digitalWrite(IN2, LOW);
  digitalWrite(IN3, HIGH);
  digitalWrite(IN4, LOW);
}

void moveBackward() {
  analogWrite(ENA, MOTOR_SPEED);
  analogWrite(ENB, MOTOR_SPEED);
  digitalWrite(IN1, LOW);
  digitalWrite(IN2, HIGH);
  digitalWrite(IN3, LOW);
  digitalWrite(IN4, HIGH);
}

void turnLeft() {
  analogWrite(ENA, MOTOR_SPEED);
  analogWrite(ENB, MOTOR_SPEED);
  digitalWrite(IN1, LOW);
  digitalWrite(IN2, HIGH);
  digitalWrite(IN3, HIGH);
  digitalWrite(IN4, LOW);
}

void turnRight() {
  analogWrite(ENA, MOTOR_SPEED);
  analogWrite(ENB, MOTOR_SPEED);
  digitalWrite(IN1, HIGH);
  digitalWrite(IN2, LOW);
  digitalWrite(IN3, LOW);
  digitalWrite(IN4, HIGH);
}

void stopCar() {
  analogWrite(ENA, 0);
  analogWrite(ENB, 0);
  digitalWrite(IN1, LOW);
  digitalWrite(IN2, LOW);
  digitalWrite(IN3, LOW);
  digitalWrite(IN4, LOW);
}
