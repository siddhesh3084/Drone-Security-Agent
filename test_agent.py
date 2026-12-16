import pytest

from database import Database
from agent import SecurityAgent
from simulator import generate_frames


@pytest.fixture
def system():

    db = Database()
    agent = SecurityAgent(db)

    yield db, agent

    db.conn.close()


# Test 1: Frame indexing

def test_frame_indexing(system):

    db, agent = system

    agent.process_video(generate_frames())

    assert len(db.get_frames()) == 14


# Test 2: Truck detection

def test_truck_detection(system):

    db, agent = system

    agent.process_video(generate_frames())

    trucks = db.search("truck")

    assert len(trucks) == 5


# Test 3: Person detection

def test_person_detection(system):

    db, agent = system

    agent.process_video(generate_frames())

    persons = db.search("person")

    assert len(persons) == 4


# Test 4: Vehicle entry counting

def test_vehicle_entries(system):

    db, agent = system

    agent.process_video(generate_frames())

    entries = db.vehicle_entries()

    truck = entries[
        entries["object_id"] == "T1"
    ]

    assert truck.iloc[0]["entries"] == 2


# Test 5: Midnight loitering

def test_midnight_loitering(system):

    db, agent = system

    agent.process_video(generate_frames())

    alerts = db.get_alerts()

    result = alerts[
        alerts["message"].str.contains("loitering")
    ]

    assert len(result) == 1

    assert result.iloc[0]["severity"] == "HIGH"

    assert result.iloc[0]["timestamp"].endswith(
        "00:01:00"
    )


# Test 6: Restricted zone

def test_restricted_zone(system):

    db, agent = system

    agent.process_video(generate_frames())

    alerts = db.get_alerts()

    assert alerts["message"].str.contains(
        "restricted zone"
    ).any()


# Test 7: Smoke detection

def test_smoke_detection(system):

    db, agent = system

    agent.process_video(generate_frames())

    alerts = db.get_alerts()

    assert "CRITICAL" in alerts["severity"].values


# Test 8: Low battery

def test_low_battery(system):

    db, agent = system

    agent.process_video(generate_frames())

    alerts = db.get_alerts()

    result = alerts[
        alerts["message"].str.contains("battery")
    ]

    assert len(result) == 1


# Test 9: Duplicate frame handling

def test_duplicate_frames(system):

    db, agent = system

    frames = generate_frames()

    agent.process_video(frames)

    agent.process_video(frames)

    assert len(db.get_frames()) == 14

    assert len(db.get_alerts()) == 4


# Test 10: Timestamp search

def test_timestamp_search(system):

    db, agent = system

    agent.process_video(generate_frames())

    result = db.search(
        start="2026-12-16 09:00:00",
        end="2026-12-16 10:00:00"
    )

    assert len(result) == 3


# Test 11: Normal daytime activity

def test_daytime_activity(system):

    db, agent = system

    agent.process_frame({
        "frame_id": 1,
        "timestamp": "2026-12-16 12:00:00",
        "location": "Main Gate",
        "description": "Person standing",
        "object_id": "P100",
        "altitude": 30,
        "battery": 90
    })

    assert db.get_alerts().empty


# Test 12: High altitude

def test_high_altitude(system):

    db, agent = system

    frame = generate_frames()[0].copy()

    frame["altitude"] = 150

    agent.process_frame(frame)

    alerts = db.get_alerts()

    assert alerts["message"].str.contains(
        "altitude"
    ).any()


# Test 13: Unknown object

def test_unknown_object(system):

    db, agent = system

    frame = generate_frames()[0].copy()

    frame["description"] = "Unidentified moving object"

    result = agent.process_frame(frame)

    assert result["object_type"] == "unknown"


# Test 14: Fire emergency

def test_fire_emergency(system):

    db, agent = system

    agent.process_frame({
        "frame_id": 1,
        "timestamp": "2026-12-16 12:00:00",
        "location": "Garage",
        "description": "Fire detected",
        "object_id": "F1",
        "altitude": 30,
        "battery": 90
    })

    alerts = db.get_alerts()

    assert len(alerts) == 1

    assert alerts.iloc[0]["severity"] == "CRITICAL"


# Test 15: Different people should not
# trigger a shared loitering alert

def test_different_persons(system):

    db, agent = system

    frames = generate_frames()[:2]

    frames[1]["object_id"] = "P999"

    agent.process_video(frames)

    assert db.get_alerts().empty