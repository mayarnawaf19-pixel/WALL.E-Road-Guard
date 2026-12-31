#pragma once
#include <stdlib.h>
#include <errno.h>
#include "rl_model.h"

namespace road_rl {
// Newline-delimited, normalized CSV. Discard whole malformed frames.
class InputFrame {
    char line[384] = {};
    size_t used = 0;
    bool bad = false;

    bool parse(float* x) {
        char* p = line;
        for (int i = 0; i < 20; ++i) {
            char* end;
            errno = 0;
            x[i] = strtof(p, &end);
            if (p == end || errno || !(x[i] >= 0 && x[i] <= 1)) return false;
            while (*end == ' ') ++end;
            if (*end != (i == 19 ? '\0' : ',')) return false;
            p = end + 1;
        }
        return true;
    }

public:
    enum Status { Pending, Ready, Error };
    Status feed(char c, float* x) {
        if (c == '\n' || c == '\r') {
            if (!used && !bad) return Pending;
            line[used] = '\0';
            bool ok = !bad && parse(x);
            bad = false;
            used = 0;
            return ok ? Ready : Error;
        }
        if (used >= sizeof(line)-1 || !((c >= '0' && c <= '9') ||
            c == ',' || c == '.' || c == '-' || c == '+' || c == ' ' ||
            c == 'e' || c == 'E')) bad = true;
        else if (!bad) line[used++] = c;
        return Pending;
    }
};

inline bool selfTest() {
    const float x[] = {0.5f,1,0.5f,1,1, 0,1,0,0,0, 1,0.43333334f,0.8f,0.5f,0,
                       1,0.69166666f,0.6f,1,1};
    const float reference[] = {49.27362f,51.034286f,50.13851f,48.854004f};
    Prediction p = predict(x, 20);
    for (int i = 0; i < 4; ++i) {
        float delta = p.q[i] - reference[i];
        if (!(delta > -0.002f && delta < 0.002f)) return false;
    }
    return p.action == Left;
}
}
