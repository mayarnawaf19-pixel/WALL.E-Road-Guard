#include "esp32/rl_model.h"
#include <cstdio>
#include <cmath>
#include <initializer_list>

int main() {
    float x[20] = {};
    if (road_rl::predict(nullptr, 20).action != road_rl::Invalid ||
        road_rl::predict(x, 19).action != road_rl::Invalid) return 1;
    for (float bad : {float(NAN), -1.f, 1.1f}) {
        x[0] = bad;
        if (road_rl::predict(x, 20).action != road_rl::Invalid) return 2;
    }
    while (std::scanf("%f", &x[0]) == 1) {
        for (int i = 1; i < 20; ++i)
            if (std::scanf("%f", &x[i]) != 1) return 3;
        auto p = road_rl::predict(x, 20);
        std::printf("%d %.9g %.9g %.9g %.9g\n", int(p.action),
                    p.q[0], p.q[1], p.q[2], p.q[3]);
    }
}

