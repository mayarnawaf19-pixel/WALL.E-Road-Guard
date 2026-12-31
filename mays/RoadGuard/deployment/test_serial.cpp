#include "esp32/input_frame.h"
#include <cassert>
#include <string>

int main() {
    using road_rl::InputFrame;
    assert(road_rl::selfTest());
    InputFrame rx;
    float values[20];
    auto send = [&](std::string line) {
        for (char c : line) assert(rx.feed(c, values) == InputFrame::Pending);
        return rx.feed('\r', values);
    };
    std::string good = "0.5,1,0.5,1,1,0,1,0,0,0,1,0.43333334,0.8,0.5,0,1,0.69166666,0.6,1,1";
    assert(send("0,1") == InputFrame::Error);
    assert(send(good + ",0") == InputFrame::Error);
    assert(send("2" + good) == InputFrame::Error);
    assert(send("nan," + good.substr(4)) == InputFrame::Error);
    assert(send(std::string(400, ' ') + good) == InputFrame::Error);
    assert(send(good) == InputFrame::Ready);
    assert(rx.feed('\n', values) == InputFrame::Pending);
    assert(road_rl::predict(values, 20).action == road_rl::Left);
}
