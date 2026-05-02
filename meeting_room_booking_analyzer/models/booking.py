from dataclasses import dataclass
from datetime import date, time, timedelta
from typing import Optional


@dataclass
class BookingRecord:
    booker: str
    department: str
    room_name: str
    booking_date: date
    start_time: time
    end_time: time
    purpose: str
    status: str

    @property
    def duration(self) -> timedelta:
        start_dt = timedelta(hours=self.start_time.hour, minutes=self.start_time.minute)
        end_dt = timedelta(hours=self.end_time.hour, minutes=self.end_time.minute)
        return end_dt - start_dt

    @property
    def duration_hours(self) -> float:
        return self.duration.total_seconds() / 3600

    def is_approved(self) -> bool:
        return self.status.strip() == "已通过"
