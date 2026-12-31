import json, os
import pandas as pd
import streamlit as st

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
st.set_page_config(page_title="Road Guard", layout="wide")
st.title("Road Guard (simulation)")

@st.fragment(run_every=1)
def view():
    try:
        live = json.load(open(os.path.join(DATA, "live.json")))
        df = pd.read_csv(os.path.join(DATA, "detections.csv"))
    except Exception:
        st.info("Run the simulation in Webots first.")
        return
    a, b, c, d = st.columns(4)
    a.metric("Speed (approx.)", f"{live['speed']:.2f} m/s")
    b.metric("Latitude", f"{live['lat']:.5f}")
    c.metric("Longitude", f"{live['lon']:.5f}")
    d.metric("Detections", len(df))
    left, right = st.columns(2)
    try:
        left.image(os.path.join(DATA, "live.png"), caption="Camera")
    except Exception:
        pass
    if len(df):
        right.map(df, size=2)
        st.dataframe(df, hide_index=True)
        cols = st.columns(4)
        for i, row in df.tail(4).reset_index(drop=True).iterrows():
            cols[i].image(os.path.join(DATA, row["image"]), caption=row["type"])

view()
