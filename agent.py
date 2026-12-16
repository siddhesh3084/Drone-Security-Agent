import re
from datetime import datetime


class SecurityAgent:

    def __init__(self, db):

        self.db = db
        self.memory = {}
        self.alert_keys = set()

    # STEP 7: Object Detection

    def detect_object(self, description):

        text = description.lower()

        objects = [
            "truck", "car", "person",
            "dog", "smoke", "fire", "drone"
        ]

        for obj in objects:

            if re.search(r"\b" + obj + r"\b", text):

                return obj

        return "unknown"

    # Activity Detection

    def detect_activity(self, description):

        activities = [
            "entering", "exiting",
            "standing", "walking",
            "parked", "returning"
        ]

        for activity in activities:

            if activity in description.lower():

                return activity

        return "observed"

    # STEP 8: Generate Security Alerts

    def raise_alert(self, frame, key,
                    severity, message, recommendation):

        # Prevent duplicate alerts

        if key in self.alert_keys:
            return

        self.alert_keys.add(key)

        self.db.save_alert(
            frame,
            severity,
            message,
            recommendation
        )

    # Check Security Rules

    def check_alerts(self, frame):

        timestamp = datetime.fromisoformat(
            frame["timestamp"]
        )

        hour = timestamp.hour

        obj = frame["object_type"]
        identity = frame["object_id"]
        location = frame["location"]

        night = hour >= 22 or hour < 5

        key = ("loitering", identity)

        # RULE 1: Midnight Loitering Detection

        if (
            obj == "person"
            and location == "Main Gate"
            and night
            and frame["activity"] == "standing"
        ):

            previous = self.memory.get(identity)

            if (
                previous is None
                or not 0 <= (
                    timestamp - previous["last"]
                ).total_seconds() <= 120
            ):

                self.memory[identity] = {
                    "first": timestamp,
                    "last": timestamp
                }

                self.alert_keys.discard(key)

            else:

                self.memory[identity]["last"] = timestamp

            duration = (
                timestamp -
                self.memory[identity]["first"]
            ).total_seconds()

            if duration >= 60:

                self.raise_alert(
                    frame,
                    key,
                    "HIGH",
                    "Person loitering at main gate",
                    "Notify security and verify activity"
                )

        else:

            self.memory.pop(identity, None)
            self.alert_keys.discard(key)

        # RULE 2: Restricted Zone Detection

        restricted_key = ("restricted", identity)

        if (
            obj == "person"
            and location == "Restricted Zone"
        ):

            self.raise_alert(
                frame,
                restricted_key,
                "HIGH",
                "Person detected in restricted zone",
                "Request security investigation"
            )

        else:

            self.alert_keys.discard(restricted_key)

        # RULE 3: Fire and Smoke Detection

        if obj in ["fire", "smoke"]:

            self.raise_alert(
                frame,
                ("hazard", identity, location),
                "CRITICAL",
                f"{obj.title()} detected at {location}",
                "Verify hazard and follow emergency procedures"
            )

        # RULE 4: Low Battery Detection

        if frame["battery"] <= 20:

            self.raise_alert(
                frame,
                ("battery",),
                "MEDIUM",
                f"Low battery: {frame['battery']}%",
                "Recommend returning drone to dock"
            )

        else:

            self.alert_keys.discard(("battery",))

        # RULE 5: High Altitude Detection

        if frame["altitude"] > 120:

            self.raise_alert(
                frame,
                ("altitude",),
                "HIGH",
                "Configured altitude limit exceeded",
                "Recommend reviewing flight altitude"
            )

        else:

            self.alert_keys.discard(("altitude",))

    # STEP 9: Process Individual Video Frame

    def process_frame(self, frame):

        frame = frame.copy()

        # Detect object

        frame["object_type"] = self.detect_object(
            frame["description"]
        )

        # Detect activity

        frame["activity"] = self.detect_activity(
            frame["description"]
        )

        # Store frame in database

        inserted = self.db.save_frame(frame)

        # Check alerts only for new frames

        if inserted:

            self.check_alerts(frame)

        return frame

    # Process Complete Video

    def process_video(self, frames):

        frames = sorted(
            frames,
            key=lambda x: (
                x["timestamp"],
                x["frame_id"]
            )
        )

        for frame in frames:

            self.process_frame(frame)


# Main Execution

if __name__ == "__main__":

    from database import Database
    from simulator import generate_frames

    # Initialize database

    db = Database()

    # Initialize security agent

    agent = SecurityAgent(db)

    # Generate simulated video frames

    frames = generate_frames()

    # Process all video frames

    agent.process_video(frames)

    # Display detected frames

    print("\n" + "=" * 70)
    print("DETECTED FRAMES")
    print("=" * 70)

    print(
        db.get_frames().to_string(index=False)
    )

    # Display security alerts

    print("\n" + "=" * 70)
    print("SECURITY ALERTS")
    print("=" * 70)

    print(
        db.get_alerts().to_string(index=False)
    )

    # Display vehicle entries

    print("\n" + "=" * 70)
    print("VEHICLE ENTRIES")
    print("=" * 70)

    print(
        db.vehicle_entries().to_string(index=False)
    )

    # Display final summary

    print("\n" + "=" * 70)
    print("FINAL SUMMARY")
    print("=" * 70)

    print("Total Frames:", len(db.get_frames()))

    print("Total Alerts:", len(db.get_alerts()))

    print("\nProcessing completed successfully.")