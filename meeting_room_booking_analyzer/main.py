#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
校园会议室预约统计工具
命令行入口
"""

import argparse
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from models import BookingRecord
from core import BookingReader, BookingAnalyzer, ReportExporter


def format_duration_hours(hours: float) -> str:
    whole_hours = int(hours)
    minutes = int((hours - whole_hours) * 60)
    if minutes > 0:
        return f"{whole_hours}小时{minutes}分钟"
    return f"{whole_hours}小时"


def print_summary(analyzer: BookingAnalyzer):
    summary = analyzer.get_total_summary()
    print("\n" + "="*60)
    print("📊 会议室预约统计概览")
    print("="*60)
    print(f"  ✅ 已通过预约总数: {summary['total_approved_bookings']} 次")
    print(f"  ⏰ 总使用时长: {format_duration_hours(summary['total_duration_hours'])}")
    print(f"  🏢 使用会议室数: {summary['unique_rooms']} 间")
    print(f"  👥 涉及部门数: {summary['unique_departments']} 个")
    print("="*60)


def print_top_rooms(top_rooms: list, sort_by: str = "bookings"):
    sort_label = "使用次数" if sort_by == "bookings" else "使用时长"
    print(f"\n🏆 使用率最高的会议室 (按{sort_label}排序)")
    print("-"*70)
    print(f"{'排名':<4} {'会议室名称':<15} {'使用次数':<8} {'总时长(小时)':<12} {'平均时长':<12}")
    print("-"*70)
    
    for rank, room in enumerate(top_rooms, start=1):
        avg_duration = round(room.total_duration_hours / room.total_bookings, 2) if room.total_bookings > 0 else 0
        print(f"{rank:<4} {room.room_name:<15} {room.total_bookings:<8} "
              f"{round(room.total_duration_hours, 2):<12} {avg_duration:<12}")
    print("-"*70)


def print_department_stats(dept_stats: list):
    print("\n📋 各部门预约统计")
    print("-"*65)
    print(f"{'部门':<15} {'预约次数':<8} {'总时长(小时)':<12} {'平均时长':<12}")
    print("-"*65)
    
    for dept in dept_stats:
        avg_duration = round(dept.total_duration_hours / dept.total_bookings, 2) if dept.total_bookings > 0 else 0
        print(f"{dept.department:<15} {dept.total_bookings:<8} "
              f"{round(dept.total_duration_hours, 2):<12} {avg_duration:<12}")
    print("-"*65)


def print_conflicts(conflicts: list):
    if not conflicts:
        print("\n✅ 未检测到预约冲突")
        return
    
    print(f"\n⚠️  检测到 {len(conflicts)} 个预约冲突")
    print("="*80)
    for i, conflict in enumerate(conflicts, start=1):
        print(f"\n冲突 #{i}:")
        print(f"  会议室: {conflict.room_name}")
        print(f"  日期: {conflict.booking1.booking_date.strftime('%Y-%m-%d')}")
        print(f"  重叠时间: {conflict.overlap_start.strftime('%H:%M')} - {conflict.overlap_end.strftime('%H:%M')}")
        print(f"  预约1: {conflict.booking1.booker} ({conflict.booking1.department}) "
              f"{conflict.booking1.start_time.strftime('%H:%M')}-{conflict.booking1.end_time.strftime('%H:%M')}")
        print(f"  预约2: {conflict.booking2.booker} ({conflict.booking2.department}) "
              f"{conflict.booking2.start_time.strftime('%H:%M')}-{conflict.booking2.end_time.strftime('%H:%M')}")
    print("="*80)


def main():
    parser = argparse.ArgumentParser(
        description="校园会议室预约统计工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例用法:
  python main.py -f data/sample_bookings.csv
  python main.py -f bookings.csv --top-n 10 --sort-by duration
  python main.py -f bookings.csv --check-conflict
  python main.py -f bookings.csv --export-top top_rooms.csv
        """
    )
    
    parser.add_argument(
        "-f", "--file",
        required=True,
        help="预约记录CSV文件路径"
    )
    
    parser.add_argument(
        "--top-n",
        type=int,
        default=5,
        help="显示Top N个会议室 (默认: 5)"
    )
    
    parser.add_argument(
        "--sort-by",
        choices=["bookings", "duration"],
        default="bookings",
        help="排序依据: bookings(使用次数) 或 duration(使用时长) (默认: bookings)"
    )
    
    parser.add_argument(
        "--check-conflict",
        action="store_true",
        help="检测预约时间冲突"
    )
    
    parser.add_argument(
        "--export-top",
        type=str,
        metavar="OUTPUT_CSV",
        help="导出使用率最高的会议室到指定CSV文件"
    )
    
    parser.add_argument(
        "--export-depts",
        type=str,
        metavar="OUTPUT_CSV",
        help="导出部门预约统计到指定CSV文件"
    )
    
    parser.add_argument(
        "--export-conflicts",
        type=str,
        metavar="OUTPUT_CSV",
        help="导出冲突检测结果到指定CSV文件 (需配合 --check-conflict 使用)"
    )

    args = parser.parse_args()

    csv_path = Path(args.file)
    if not csv_path.exists():
        print(f"❌ 错误: 文件不存在 - {csv_path}")
        sys.exit(1)

    try:
        print(f"📂 正在读取数据: {csv_path}")
        reader = BookingReader(csv_path)
        records = reader.read_approved()
        
        if not records:
            print("⚠️  没有找到状态为'已通过'的预约记录")
            sys.exit(0)
        
        print(f"✅ 成功读取 {len(records)} 条已通过的预约记录")
        
        analyzer = BookingAnalyzer(records)
        
        print_summary(analyzer)
        
        top_rooms = analyzer.get_top_rooms(n=args.top_n, by=args.sort_by)
        print_top_rooms(top_rooms, sort_by=args.sort_by)
        
        dept_stats = analyzer.get_top_departments(n=100, by="bookings")
        print_department_stats(dept_stats)
        
        if args.check_conflict:
            conflicts = analyzer.detect_conflicts()
            print_conflicts(conflicts)
            
            if args.export_conflicts and conflicts:
                output_path = ReportExporter.export_conflicts(conflicts, args.export_conflicts)
                print(f"\n📤 冲突检测结果已导出到: {output_path}")
        
        if args.export_top:
            all_rooms_sorted = analyzer.get_top_rooms(n=1000, by=args.sort_by)
            output_path = ReportExporter.export_top_rooms(
                all_rooms_sorted, 
                args.export_top,
                sort_by=args.sort_by
            )
            print(f"\n📤 会议室使用率统计已导出到: {output_path}")
        
        if args.export_depts:
            all_depts = list(analyzer.get_department_statistics().values())
            output_path = ReportExporter.export_department_stats(all_depts, args.export_depts)
            print(f"\n📤 部门预约统计已导出到: {output_path}")
        
        print("\n✨ 统计完成!")
        
    except Exception as e:
        print(f"❌ 发生错误: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
