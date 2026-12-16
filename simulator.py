def generate_frames():

    data = [
        ("00:00", "Main Gate", "Person standing", "P1", 30, 98),
        ("00:01", "Main Gate", "Person standing", "P1", 30, 97),
        ("00:02", "Main Gate", "Person standing", "P1", 30, 96),
        ("06:00", "Garden", "Dog walking", "D1", 25, 90),
        ("09:00", "Main Gate", "Blue Ford F150 truck entering", "T1", 30, 85),
        ("09:01", "Parking", "Blue Ford F150 truck parked", "T1", 35, 84),
        ("10:00", "Main Gate", "Blue Ford F150 truck exiting", "T1", 30, 80),
        ("11:00", "Parking", "White car parked", "C1", 30, 75),
        ("12:00", "Main Gate", "Blue Ford F150 truck entering", "T1", 30, 70),
        ("12:01", "Garage", "Blue Ford F150 truck parked", "T1", 25, 69),
        ("15:00", "Restricted Zone", "Person walking", "P2", 25, 50),
        ("17:00", "Garden", "Smoke detected", "S1", 30, 35),
        ("18:00", "Main Gate", "Red car entering", "C2", 30, 15),
        ("18:01", "Dock", "Drone returning", "DR1", 10, 10)
    ]

    frames = []

    for i, item in enumerate(data, 1):

        time, location, description, object_id, altitude, battery = item

        frames.append({
            "frame_id": i,
            "timestamp": f"2026-12-16 {time}:00",
            "location": location,
            "description": description,
            "object_id": object_id,
            "altitude": altitude,
            "battery": battery
        })

    return frames


if __name__ == "__main__":

    for frame in generate_frames():
        print(frame)