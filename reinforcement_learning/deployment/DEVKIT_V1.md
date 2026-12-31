# Phase 7 | ESP32 DevKit V1 bench test

Use the DOIT ESP32 DEVKIT V1 board profile (esp32:esp32:esp32doit-devkit-v1).
The sketch is a USB serial inference demo. It does not drive actuators.
The input protocol is provisional until the team agrees on data transport.

## Arduino IDE

1. Extract the full esp32 folder. Keep esp32.ino, input_frame.h, rl_model.h,
   rl_model.cpp and model_weights.h together. Git excludes the weights.
   When working from a clone, follow the export instructions in README.md.
2. Open esp32/esp32.ino. Select the board profile above, verify and select
   the USB port corresponding to the test board before uploading.
   Uploading replaces the application already on that board.
3. Open Serial Monitor at 115200 baud with Newline. Press EN to see startup.
   Expected: SELFTEST OK. On SELFTEST FAILED, inference is disabled.
4. Paste one line below, send, and wait for a reply before sending another.

Expected ACTION 1 LEFT for the two-hazard mock frame:

```
0.5,1,0.5,1,1,0,1,0,0,0,1,0.43333334,0.8,0.5,0,1,0.69166666,0.6,1,1
```

Expected ACTION 0 FORWARD:

```
0,1,0,0.95,0.96666664,1,0.9338349,0.78796214,0.91275555,0,0,1,0,0,0,1,0.28075534,0.46187204,0.040973525,1
```

Expected ACTION 2 RIGHT:

```
0,1,0,0.825,0.8833333,1,0.5171682,0.78796214,0.91275555,0,0,1,0,0,0,0,1,0,0,0
```

## Interface

Send 20 normalized decimal numbers in the exact order in README.md.
Use a decimal point and commas, maximum 383 ASCII characters before CR or LF.
The reply includes the chosen action, four Q estimates in action order and
US, the local inference time in microseconds excluding serial I/O.
Action 3 is SLOW. Q values are expected returns, not probabilities.

Send 0,1 to test rejection. Expect ERR FRAME and no action. Empty lines
are ignored. The parser validates syntax, count and range only. It cannot
identify stale data, absent sensors or impossible states. Always end each
frame with a newline. Do not feed raw measurements into this sketch.

## Host checks

From the project root with g++ installed:

```powershell
g++ -std=c++11 -O2 deployment/test_serial.cpp deployment/esp32/rl_model.cpp -o "$env:TEMP/road_devkit_check.exe"
& "$env:TEMP/road_devkit_check.exe"
```

The test exits with code zero on success. Hardware testing must separately
confirm the boot message, known action examples and response times.
