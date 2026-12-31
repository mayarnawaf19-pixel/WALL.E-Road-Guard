// ESP32 DevKit V1. Serial diagnostics only. No actuator outputs.
#include "input_frame.h"

road_rl::InputFrame receiver;
bool verified = false;
float observation[20];

void setup() {
    Serial.begin(115200);
    verified = road_rl::selfTest();
    Serial.println(verified ? "SELFTEST OK" : "SELFTEST FAILED");
}

void loop() {
    if (!verified || !Serial.available()) {
        delay(1);
        return;
    }
    auto status = receiver.feed((char)Serial.read(), observation);
    if (status == road_rl::InputFrame::Pending) return;
    if (status == road_rl::InputFrame::Error) {
        Serial.println("ERR FRAME");
        return;
    }
    unsigned long started = micros();
    auto p = road_rl::predict(observation, 20);
    unsigned long elapsed = micros() - started;
    if (p.action == road_rl::Invalid) {
        Serial.println("ERR INPUT");
        return;
    }
    const char* names[] = {"FORWARD","LEFT","RIGHT","SLOW"};
    Serial.printf("ACTION %d %s Q %.5f %.5f %.5f %.5f US %lu\n",
                  (int)p.action, names[p.action], p.q[0], p.q[1], p.q[2], p.q[3], elapsed);
}
