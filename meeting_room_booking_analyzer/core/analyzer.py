from dataclasses import dataclass, field
from typing import List, Dict, Optional
from collections import defaultdict

from models import BookingRecord


@dataclass
class RoomStats:
    room_name: str
    total_bookings: int = 0
    total_duration_hours: float = 0.0
    bookings: List[BookingRecord] = field(default_factory=list, repr=False)


@dataclass
class DepartmentStats:
    department: str
    total_bookings: int = 0
    total_duration_hours: float = 0.0
    bookings: List[BookingRecord] = field(default_factory=list, repr=False)


class BookingAnalyzer:
    def __init__(self, records: List[BookingRecord]):
        self.records = records
        self._room_stats: Optional[Dict[str, RoomStats]] = None
        self._dept_stats: Optional[Dict[str, DepartmentStats]] = None

    def get_room_statistics(self, force_refresh: bool = False) -> Dict[str, RoomStats]:
        if self._room_stats is not None and not force_refresh:
            return self._room_stats

        room_stats: Dict[str, RoomStats] = defaultdict(lambda: RoomStats(room_name=""))
        
        for record in self.records:
            stats = room_stats[record.room_name]
            if stats.room_name == "":
                stats.room_name = record.room_name
            stats.total_bookings += 1
            stats.total_duration_hours += record.duration_hours
            stats.bookings.append(record)

        self._room_stats = dict(room_stats)
        return self._room_stats

    def get_department_statistics(self, force_refresh: bool = False) -> Dict[str, DepartmentStats]:
        if self._dept_stats is not None and not force_refresh:
            return self._dept_stats

        dept_stats: Dict[str, DepartmentStats] = defaultdict(lambda: DepartmentStats(department=""))
        
        for record in self.records:
            stats = dept_stats[record.department]
            if stats.department == "":
                stats.department = record.department
            stats.total_bookings += 1
            stats.total_duration_hours += record.duration_hours
            stats.bookings.append(record)

        self._dept_stats = dict(dept_stats)
        return self._dept_stats

    def get_top_rooms(self, n: int = 5, by: str = "bookings") -> List[RoomStats]:
        if by not in ["bookings", "duration"]:
            raise ValueError("排序依据只能是 'bookings' 或 'duration'")

        room_stats = self.get_room_statistics()
        rooms = list(room_stats.values())

        if by == "bookings":
            rooms.sort(key=lambda x: x.total_bookings, reverse=True)
        else:
            rooms.sort(key=lambda x: x.total_duration_hours, reverse=True)

        return rooms[:n]

    def get_top_departments(self, n: int = 5, by: str = "bookings") -> List[DepartmentStats]:
        if by not in ["bookings", "duration"]:
            raise ValueError("排序依据只能是 'bookings' 或 'duration'")

        dept_stats = self.get_department_statistics()
        depts = list(dept_stats.values())

        if by == "bookings":
            depts.sort(key=lambda x: x.total_bookings, reverse=True)
        else:
            depts.sort(key=lambda x: x.total_duration_hours, reverse=True)

        return depts[:n]

    def get_total_summary(self) -> dict:
        room_stats = self.get_room_statistics()
        dept_stats = self.get_department_statistics()

        total_bookings = len(self.records)
        total_duration = sum(r.duration_hours for r in self.records)
        unique_rooms = len(room_stats)
        unique_depts = len(dept_stats)

        return {
            "total_approved_bookings": total_bookings,
            "total_duration_hours": round(total_duration, 2),
            "unique_rooms": unique_rooms,
            "unique_departments": unique_depts,
        }
