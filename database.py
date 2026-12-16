import sqlite3
import pandas as pd


class Database:

    def __init__(self):

        self.conn = sqlite3.connect(
            ":memory:",
            check_same_thread=False
        )

        self.conn.executescript("""
            CREATE TABLE frames (
                frame_id INTEGER PRIMARY KEY,
                timestamp TEXT,
                location TEXT,
                description TEXT,
                object_id TEXT,
                object_type TEXT,
                activity TEXT,
                altitude REAL,
                battery REAL
            );

            CREATE TABLE alerts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                frame_id INTEGER,
                timestamp TEXT,
                severity TEXT,
                message TEXT,
                recommendation TEXT
            );

            CREATE INDEX idx_time
            ON frames(timestamp);

            CREATE INDEX idx_object
            ON frames(object_type);
        """)

    def save_frame(self, frame):

        cursor = self.conn.execute("""
            INSERT OR IGNORE INTO frames
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            frame["frame_id"],
            frame["timestamp"],
            frame["location"],
            frame["description"],
            frame["object_id"],
            frame["object_type"],
            frame["activity"],
            frame["altitude"],
            frame["battery"]
        ))

        self.conn.commit()

        return cursor.rowcount == 1

    def save_alert(self, frame, severity,
                   message, recommendation):

        self.conn.execute("""
            INSERT INTO alerts (
                frame_id, timestamp, severity,
                message, recommendation
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            frame["frame_id"],
            frame["timestamp"],
            severity,
            message,
            recommendation
        ))

        self.conn.commit()

    def get_frames(self):

        return pd.read_sql_query(
            "SELECT * FROM frames ORDER BY timestamp",
            self.conn
        )

    def get_alerts(self):

        return pd.read_sql_query(
            "SELECT * FROM alerts ORDER BY timestamp",
            self.conn
        )

    def search(self, object_type="All",
               start=None, end=None):

        query = "SELECT * FROM frames WHERE 1=1"
        params = []

        if object_type != "All":

            query += " AND object_type = ?"
            params.append(object_type)

        if start:

            query += " AND timestamp >= ?"
            params.append(start)

        if end:

            query += " AND timestamp <= ?"
            params.append(end)

        query += " ORDER BY timestamp"

        return pd.read_sql_query(
            query, self.conn, params=params
        )

    def vehicle_entries(self):

        return pd.read_sql_query("""
            WITH history AS (
                SELECT *,
                    LAG(activity) OVER (
                        PARTITION BY object_id
                        ORDER BY timestamp, frame_id
                    ) AS previous_activity
                FROM frames
                WHERE object_type IN ('truck', 'car')
            )

            SELECT object_id, COUNT(*) AS entries
            FROM history
            WHERE activity = 'entering'
            AND (
                previous_activity IS NULL
                OR previous_activity = 'exiting'
            )
            GROUP BY object_id
        """, self.conn)


if __name__ == "__main__":

    db = Database()
    print("Database created successfully")