import csv
from pathlib import Path
from typing import List, Optional

from .analyzer import RoomStats, DepartmentStats, ConflictInfo


class ReportExporter:
    @staticmethod
    def export_top_rooms(top_rooms: List[RoomStats], output_path: str | Path,
                          sort_by: str = "bookings") -> Path:
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        headers = ["排名", "会议室名称", "使用次数", "总使用时长(小时)", "平均每次时长(小时)"]
        
        rows = []
        for rank, room in enumerate(top_rooms, start=1):
            avg_duration = 0.0
            if room.total_bookings > 0:
                avg_duration = round(room.total_duration_hours / room.total_bookings, 2)
            
            rows.append([
                rank,
                room.room_name,
                room.total_bookings,
                round(room.total_duration_hours, 2),
                avg_duration
            ])

        with open(output_path, "w", encoding="utf-8-sig", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(headers)
            writer.writerows(rows)

        return output_path

    @staticmethod
    def export_department_stats(dept_stats: List[DepartmentStats], output_path: str | Path) -> Path:
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        headers = ["部门", "预约次数", "总使用时长(小时)", "平均每次时长(小时)"]
        
        rows = []
        for dept in dept_stats:
            avg_duration = 0.0
            if dept.total_bookings > 0:
                avg_duration = round(dept.total_duration_hours / dept.total_bookings, 2)
            
            rows.append([
                dept.department,
                dept.total_bookings,
                round(dept.total_duration_hours, 2),
                avg_duration
            ])

        rows.sort(key=lambda x: x[1], reverse=True)

        with open(output_path, "w", encoding="utf-8-sig", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(headers)
            writer.writerows(rows)

        return output_path

    @staticmethod
    def export_conflicts(conflicts: List[ConflictInfo], output_path: str | Path) -> Path:
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        headers = ["会议室名称", "预约日期", "冲突类型", "预约人1", "部门1", 
                   "开始时间1", "结束时间1", "用途1",
                   "预约人2", "部门2", "开始时间2", "结束时间2", "用途2",
                   "重叠开始时间", "重叠结束时间"]
        
        rows = []
        for conflict in conflicts:
            rows.append([
                conflict.room_name,
                conflict.booking1.booking_date.strftime("%Y-%m-%d"),
                "时间重叠",
                conflict.booking1.booker,
                conflict.booking1.department,
                conflict.booking1.start_time.strftime("%H:%M"),
                conflict.booking1.end_time.strftime("%H:%M"),
                conflict.booking1.purpose,
                conflict.booking2.booker,
                conflict.booking2.department,
                conflict.booking2.start_time.strftime("%H:%M"),
                conflict.booking2.end_time.strftime("%H:%M"),
                conflict.booking2.purpose,
                conflict.overlap_start.strftime("%H:%M"),
                conflict.overlap_end.strftime("%H:%M")
            ])

        with open(output_path, "w", encoding="utf-8-sig", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(headers)
            writer.writerows(rows)

        return output_path

    @staticmethod
    def export_detailed_bookings(bookings: List, output_path: str | Path) -> Path:
        from models import BookingRecord
        
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        headers = ["预约人", "部门", "会议室名称", "预约日期", "开始时间", 
                   "结束时间", "使用时长(小时)", "用途", "状态"]
        
        rows = []
        for booking in bookings:
            if not isinstance(booking, BookingRecord):
                continue
            
            rows.append([
                booking.booker,
                booking.department,
                booking.room_name,
                booking.booking_date.strftime("%Y-%m-%d"),
                booking.start_time.strftime("%H:%M"),
                booking.end_time.strftime("%H:%M"),
                round(booking.duration_hours, 2),
                booking.purpose,
                booking.status
            ])

        with open(output_path, "w", encoding="utf-8-sig", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(headers)
            writer.writerows(rows)

        return output_path
