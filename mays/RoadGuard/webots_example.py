"""Controller call pattern only. No Webots import, movement or automatic upload."""
from bridge import Local, Board, ACTIONS


def decide(client, normalized_state):
    # Caller must check sensor validity, units and timestamp before calling.
    code, q, inference_us = client.predict(normalized_state)
    return {"code": code, "action": ACTIONS[code], "q": q, "us": inference_us}


if __name__ == "__main__":
    # In the actual controller create one client outside the tick loop.
    # For a verified board use Board(port) and close it in a finally block.
    # Read fresh state each decision tick. Pause on any error.
    sample = [0.5,1,0.5,1,1,0,1,0,0,0,1,0.43333334,0.8,0.5,0,1,0.69166666,0.6,1,1]
    print(decide(Local(), sample))
