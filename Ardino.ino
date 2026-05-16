// =========================================
// AI DROWSINESS ALERT SYSTEM
// =========================================

// ---------- LDR + BUZZER ----------
#define LDR_PIN 34
#define BUZZER_PIN 18

// ---------- RED LEDs ----------
#define R1 13
#define R2 27

// ---------- ORANGE LEDs ----------
#define O1 33
#define O2 26

// ---------- GREEN LEDs ----------
#define G1 14
#define G2 25

void setup()
{
  Serial.begin(115200);

  // LED PINS
  pinMode(R1, OUTPUT);
  pinMode(R2, OUTPUT);

  pinMode(O1, OUTPUT);
  pinMode(O2, OUTPUT);

  pinMode(G1, OUTPUT);
  pinMode(G2, OUTPUT);

  // BUZZER
  pinMode(BUZZER_PIN, OUTPUT);

  // OFF initially
  allOff();
}

// =========================================

void loop()
{
  // SEND LDR VALUE TO PYTHON
  int ldrValue = analogRead(LDR_PIN);

  Serial.println(ldrValue);

  // RECEIVE STATE FROM PYTHON
  if (Serial.available())
  {
    char command = Serial.read();

    // =========================
    // ACTIVE STATE
    // =========================
    if (command == 'A')
    {
      digitalWrite(G1, HIGH);
      digitalWrite(G2, HIGH);

      digitalWrite(O1, LOW);
      digitalWrite(O2, LOW);

      digitalWrite(R1, LOW);
      digitalWrite(R2, LOW);

      digitalWrite(BUZZER_PIN, LOW);
    }

    // =========================
    // DROWSY STATE
    // =========================
    else if (command == 'D')
    {
      digitalWrite(G1, LOW);
      digitalWrite(G2, LOW);

      digitalWrite(O1, HIGH);
      digitalWrite(O2, HIGH);

      digitalWrite(R1, LOW);
      digitalWrite(R2, LOW);

      // WARNING BEEP
      digitalWrite(BUZZER_PIN, HIGH);
      delay(150);

      digitalWrite(BUZZER_PIN, LOW);
      delay(150);
    }

    // =========================
    // SLEEPING STATE
    // =========================
    else if (command == 'S')
    {
      digitalWrite(G1, LOW);
      digitalWrite(G2, LOW);

      digitalWrite(O1, LOW);
      digitalWrite(O2, LOW);

      digitalWrite(R1, HIGH);
      digitalWrite(R2, HIGH);

      digitalWrite(BUZZER_PIN, HIGH);
    }
  }

  delay(50);
}

// =========================================

void allOff()
{
  digitalWrite(R1, LOW);
  digitalWrite(R2, LOW);

  digitalWrite(O1, LOW);
  digitalWrite(O2, LOW);

  digitalWrite(G1, LOW);
  digitalWrite(G2, LOW);

  digitalWrite(BUZZER_PIN, LOW);
}