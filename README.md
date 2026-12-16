# Drone Security Analyst Agent

## Project Overview

An AI-powered surveillance prototype that processes
simulated drone video frames and telemetry to detect
objects, maintain contextual memory and generate
security alerts.

## Features

- Simulated drone video and telemetry
- Object and activity detection
- Contextual loitering detection
- Vehicle entry counting
- Security and safety alerts
- SQLite frame indexing
- AI video summary
- Natural-language question answering
- Interactive Streamlit dashboard
- Dynamic emergency testing

## Technology Stack

- Python
- Streamlit
- SQLite
- Pandas
- Gemini API
- Pytest

## Installation

pip install -r requirements.txt

## Run Application

streamlit run app.py

## Run Tests

python -m pytest -v

## Limitations

The prototype uses simulated text descriptions
and tracking identities instead of actual video.

Storage is session-based.

## Future Scope

- Real-time drone video ingestion
- YOLO object detection
- ByteTrack object tracking
- Vision-language models
- Kafka streaming
- OpenSearch indexing
- PostgreSQL persistent storage