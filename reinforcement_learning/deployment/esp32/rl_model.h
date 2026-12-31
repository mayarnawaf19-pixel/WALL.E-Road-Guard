#pragma once
#include <stddef.h>

namespace road_rl {
enum Action { Invalid = -1, Forward = 0, Left = 1, Right = 2, Slow = 3 };
struct Prediction {
    Action action;
    float q[4];
};
// Input must already follow the training observation contract.
Prediction predict(const float* obs, size_t count);
}
