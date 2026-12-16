import streamlit as st
import time

from datetime import datetime
from simulator import generate_frames
from database import Database
from agent import SecurityAgent
from ai_service import AIService


st.set_page_config(
    page_title="Drone Security Agent",
    page_icon="🛡️",
    layout="wide"
)

st.title("🛡️ Drone Security Analyst Agent")

st.caption(
    "AI-powered property surveillance system"
)


if "db" not in st.session_state:

    st.session_state.db = Database()

    st.session_state.agent = SecurityAgent(
        st.session_state.db
    )

    st.session_state.history = []


db = st.session_state.db

agent = st.session_state.agent


try:

    api_key = st.secrets.get(
        "GEMINI_API_KEY", ""
    )

except Exception:

    api_key = ""

ai = AIService(db, api_key)

frames = db.get_frames()
alerts = db.get_alerts()
entries = db.vehicle_entries()


st.sidebar.title("Drone Control Panel")

delay = st.sidebar.slider(
    "Simulation Delay",
    0.0, 1.0, 0.2
)


if st.sidebar.button("Run Simulation"):

    db = Database()
    agent = SecurityAgent(db)

    st.session_state.db = db
    st.session_state.agent = agent
    st.session_state.history = []

    data = generate_frames()

    progress = st.progress(0)
    status = st.empty()
    live_alert = st.empty()

    for i, frame in enumerate(data):

        previous_count = len(db.get_alerts())

        agent.process_frame(frame)

        status.info(
            f"Processing Frame {frame['frame_id']}: "
            f"{frame['description']}"
        )

        current_alerts = db.get_alerts()

        if len(current_alerts) > previous_count:

            live_alert.warning(
                current_alerts.iloc[-1]["message"]
            )

        progress.progress(
            (i + 1) / len(data)
        )

        time.sleep(delay)

    status.success("Simulation completed")


if st.sidebar.button("Reset"):

    st.session_state.db = Database()

    st.session_state.agent = SecurityAgent(
        st.session_state.db
    )

    st.session_state.history = []

    st.rerun()


frames = db.get_frames()

alerts = db.get_alerts()

entries = db.vehicle_entries()


# Dashboard metrics

c1, c2, c3, c4 = st.columns(4)

c1.metric("Total Frames", len(frames))

c2.metric(
    "Tracked Objects",
    frames["object_id"].nunique()
)

c3.metric("Security Alerts", len(alerts))

c4.metric(
    "Battery",
    f"{frames.iloc[-1]['battery']}%"
    if not frames.empty else "N/A"
)


# Dashboard tabs

tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "Overview",
    "Event Logs",
    "Alerts",
    "Frame Search",
    "AI Assistant",
    "Custom Frame"
])


with tab1:

    st.subheader("Object Observations")

    if not frames.empty:

        st.bar_chart(
            frames["object_type"].value_counts()
        )

        st.subheader("Battery History")

        st.line_chart(
            frames.set_index("timestamp")["battery"]
        )

    st.subheader("Vehicle Entry History")

    st.dataframe(entries)

    if st.button("Generate AI Summary"):

        st.info(ai.summarize())


with tab2:

    st.subheader("Indexed Event Logs")

    st.dataframe(frames)

    st.download_button(
        "Download Logs",
        frames.to_csv(index=False),
        "logs.csv"
    )


with tab3:

    st.subheader("Security Alerts")

    for row in alerts.itertuples():

        message = (
            f"{row.timestamp} | {row.severity}\n\n"
            f"{row.message}\n\n"
            f"Recommendation: {row.recommendation}"
        )

        if row.severity in ["HIGH", "CRITICAL"]:

            st.error(message)

        else:

            st.warning(message)


with tab4:

    st.subheader("Search Video Frames")

    obj = st.selectbox(
        "Select Object",
        [
            "All", "person", "truck", "car",
            "dog", "smoke", "fire",
            "drone", "unknown"
        ]
    )

    start = None
    end = None

    if st.checkbox("Filter by Time"):

        start = st.text_input(
            "Start Time",
            "2026-12-16 00:00:00"
        )

        end = st.text_input(
            "End Time",
            "2026-12-16 23:59:59"
        )

    result = db.search(obj, start, end)

    st.write("Matching Frames:", len(result))

    st.dataframe(result)


with tab5:

    st.subheader("Ask the AI Agent")

    for message in st.session_state.history:

        with st.chat_message(message["role"]):

            st.write(message["content"])

    question = st.chat_input(
        "Ask about surveillance activity"
    )

    if question:

        history = st.session_state.history[-8:]

        with st.chat_message("user"):

            st.write(question)

        with st.chat_message("assistant"):

            with st.spinner("Analyzing..."):

                answer = ai.ask(question, history)

                st.write(answer)

        st.session_state.history.extend([
            {"role": "user", "content": question},
            {"role": "assistant", "content": answer}
        ])


with tab6:

    st.subheader("Test Emergency Scenarios")

    with st.form("custom_frame"):

        description = st.text_input(
            "Description",
            "Fire detected"
        )

        location = st.selectbox(
            "Location",
            [
                "Garage", "Main Gate",
                "Garden", "Parking",
                "Restricted Zone", "Dock"
            ]
        )

        identity = st.text_input(
            "Object ID", "CUSTOM1"
        )

        timestamp = st.text_input(
            "Timestamp",
            "2026-12-16 23:30:00"
        )

        battery = st.slider(
            "Battery", 0, 100, 80
        )

        altitude = st.number_input(
            "Altitude", 0, 500, 30
        )

        submit = st.form_submit_button(
            "Process Frame"
        )

    if submit:

        try:

            timestamp = datetime.fromisoformat(
                timestamp
            ).strftime("%Y-%m-%d %H:%M:%S")

            if not description.strip() or not identity.strip():

                st.error("Description and ID are required")

            elif (
                not frames.empty
                and timestamp < frames["timestamp"].max()
            ):

                st.error("Timestamp must follow previous frames")

            else:

                frame_id = (
                    int(frames["frame_id"].max()) + 1
                    if not frames.empty else 1
                )

                agent.process_frame({
                    "frame_id": frame_id,
                    "timestamp": timestamp,
                    "description": description,
                    "location": location,
                    "object_id": identity,
                    "battery": battery,
                    "altitude": altitude
                })

                st.rerun()

        except ValueError:

            st.error("Invalid timestamp")