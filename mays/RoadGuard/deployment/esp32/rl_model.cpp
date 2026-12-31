#include "rl_model.h"
#include "model_weights.h"

namespace road_rl {
static_assert(sizeof(float) == 4, "Float32 required");

template<size_t Inputs, size_t Outputs>
static void dense(const float* x, const float (&w)[Inputs * Outputs],
                  const float (&b)[Outputs], float* y, bool relu) {
    for (size_t row = 0; row < Outputs; ++row) {
        float sum = b[row];
        for (size_t col = 0; col < Inputs; ++col)
            sum += w[row * Inputs + col] * x[col];
        y[row] = relu && sum < 0 ? 0 : sum;
    }
}

Prediction predict(const float* obs, size_t count) {
    Prediction result = {Invalid, {}};
    if (!obs || count != 20) return result;
    for (size_t i = 0; i < count; ++i)
        if (!(obs[i] >= 0 && obs[i] <= 1)) return result;
    float a[64], b[64];
    dense<20, 64>(obs, weights0, bias0, a, true);
    dense<64, 64>(a, weights1, bias1, b, true);
    dense<64, 4>(b, weights2, bias2, result.q, false);
    int best = 0;
    for (int i = 1; i < 4; ++i)
        if (result.q[i] > result.q[best]) best = i;
    result.action = static_cast<Action>(best);
    return result;
}
}
