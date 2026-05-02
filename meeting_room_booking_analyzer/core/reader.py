import csv
from datetime import datetime, date, time
from pathlib import Path
from typing import List, Optional, Callable

from models import BookingRecord


class BookingReader:
    DEFAULT_DATE_FORMAT = "%Y-%m-%d"
    DEFAULT_TIME_FORMAT = "%H:%M"

    FIELD_MAPPING = {
        "预约人": "booker",
        "部门": "department",
        "会议室名称": "room_name",
        "预约日期": "booking_date",
        "开始时间": "start_time",
        "结束时间": "end_time",
        "用途": "purpose",
        "状态": "status",
    }

    def __init__(self, csv_path: str | Path):
        self.csv_path = Path(csv_path)
        self.field_mapping = self.FIELD_MAPPING.copy()

    def read(self, filter_func: Optional[Callable[[BookingRecord], bool]] = None) -> List[BookingRecord]:
        if not self.csv_path.exists():
            raise FileNotFoundError(f"CSV文件不存在: {self.csv_path}")

        records = []
        with open(self.csv_path, "r", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            for row_num, row in enumerate(reader, start=2):
                try:
                    record = self._parse_row(row, row_num)
                    if filter_func is None or filter_func(record):
                        records.append(record)
                except Exception as e:
                    raise ValueError(f"解析第 {row_num} 行数据失败: {e}") from e

        return records

    def read_approved(self) -> List[BookingRecord]:
        return self.read(filter_func=lambda r: r.is_approved())

    def _parse_row(self, row: dict, row_num: int) -> BookingRecord:
        def get_field(key: str) -> str:
            mapped_key = self.field_mapping.get(key, key)
            if key in row:
                return row[key].strip()
            if mapped_key in row:
                return row[mapped_key].strip()
            raise ValueError(f"缺少必填字段: {key}")

        booking_date = self._parse_date(get_field("预约日期"))
        start_time = self._parse_time(get_field("开始时间"))
        end_time = self._parse_time(get_field("结束时间"))

        return BookingRecord(
            booker=get_field("预约人"),
            department=get_field("部门"),
            room_name=get_field("会议室名称"),
            booking_date=booking_date,
            start_time=start_time,
            end_time=end_time,
            purpose=get_field("用途"),
            status=get_field("状态"),
        )

    def _parse_date(self, date_str: str) -> date:
        for fmt in [self.DEFAULT_DATE_FORMAT, "%Y/%m/%d", "%d-%m-%Y", "%d/%m/%Y"]:
            try:
                return datetime.strptime(date_str, fmt).date()
            except ValueError:
                continue
        raise ValueError(f"无法解析日期格式: {date_str}")

    def _parse_time(self, time_str: str) -> time:
        for fmt in [self.DEFAULT_TIME_FORMAT, "%H:%M:%S", "%H点%M分"]:
            try:
                return datetime.strptime(time_str, fmt).time()
            except ValueError:
                continue
        raise ValueError(f"无法解析时间格式: {time_str}")
