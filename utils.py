"""
Utility functions for the timetable generator
"""
import json
import csv
from typing import Dict, List
from models import Timetable, School, TimeTableEntry


def export_to_csv(timetable: Timetable, filename: str = "timetable.csv"):
    """Export timetable to CSV format"""
    with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
        fieldnames = ['Class', 'Day', 'Period', 'Time', 'Subject', 'Teacher', 'Room']
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        
        writer.writeheader()
        for entry in sorted(timetable.entries, 
                          key=lambda e: (e.class_obj.name, e.time_slot.day.value, e.time_slot.period)):
            writer.writerow({
                'Class': entry.class_obj.name,
                'Day': entry.time_slot.day.name,
                'Period': entry.time_slot.period,
                'Time': f"{entry.time_slot.start_time}-{entry.time_slot.end_time}",
                'Subject': entry.subject.name,
                'Teacher': entry.teacher.name,
                'Room': entry.room.name
            })
    
    print(f"Timetable exported to {filename}")


def export_to_json(timetable: Timetable, filename: str = "timetable.json"):
    """Export timetable to JSON format"""
    data = timetable.export_to_dict()
    
    with open(filename, 'w', encoding='utf-8') as jsonfile:
        json.dump(data, jsonfile, indent=2, ensure_ascii=False)
    
    print(f"Timetable exported to {filename}")


def generate_html_timetable(timetable: Timetable, filename: str = "timetable.html"):
    """Generate an HTML view of the timetable"""
    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Timetable - {school_name}</title>
        <style>
            body {{
                font-family: Arial, sans-serif;
                margin: 20px;
                background-color: #f5f5f5;
            }}
            h1 {{
                color: #333;
                text-align: center;
            }}
            .class-section {{
                background-color: white;
                margin: 20px 0;
                padding: 20px;
                border-radius: 8px;
                box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            }}
            h2 {{
                color: #2c3e50;
                border-bottom: 2px solid #3498db;
                padding-bottom: 10px;
            }}
            table {{
                width: 100%;
                border-collapse: collapse;
                margin-top: 15px;
            }}
            th, td {{
                border: 1px solid #ddd;
                padding: 12px;
                text-align: center;
            }}
            th {{
                background-color: #3498db;
                color: white;
                font-weight: bold;
            }}
            tr:nth-child(even) {{
                background-color: #f9f9f9;
            }}
            .subject {{
                font-weight: bold;
                color: #2c3e50;
            }}
            .teacher {{
                color: #7f8c8d;
                font-size: 0.9em;
            }}
            .room {{
                color: #95a5a6;
                font-size: 0.85em;
            }}
            .empty {{
                color: #bdc3c7;
                font-style: italic;
            }}
            @media print {{
                .class-section {{
                    page-break-after: always;
                }}
            }}
        </style>
    </head>
    <body>
        <h1>Timetable - {school_name}</h1>
        {content}
    </body>
    </html>
    """
    
    content = ""
    
    # Generate timetable for each class
    for class_obj in timetable.school.classes:
        class_schedule = timetable.get_class_schedule(class_obj)
        
        # Organize by day and period
        schedule_grid = {}
        for entry in class_schedule:
            day = entry.time_slot.day.name
            period = entry.time_slot.period
            
            if day not in schedule_grid:
                schedule_grid[day] = {}
            
            schedule_grid[day][period] = entry
        
        # Create table
        class_html = f'<div class="class-section"><h2>{class_obj.name}</h2><table>'
        
        # Header
        class_html += '<tr><th>Period/Day</th>'
        for day in timetable.school.working_days:
            class_html += f'<th>{day.name}</th>'
        class_html += '</tr>'
        
        # Rows for each period
        for period in range(1, timetable.school.periods_per_day + 1):
            class_html += f'<tr><th>Period {period}</th>'
            
            for day in timetable.school.working_days:
                day_name = day.name
                if day_name in schedule_grid and period in schedule_grid[day_name]:
                    entry = schedule_grid[day_name][period]
                    class_html += f'''
                    <td>
                        <div class="subject">{entry.subject.name}</div>
                        <div class="teacher">{entry.teacher.name}</div>
                        <div class="room">{entry.room.name}</div>
                    </td>
                    '''
                else:
                    class_html += '<td><span class="empty">-</span></td>'
            
            class_html += '</tr>'
        
        class_html += '</table></div>'
        content += class_html
    
    html = html.format(school_name=timetable.school.name, content=content)
    
    with open(filename, 'w', encoding='utf-8') as htmlfile:
        htmlfile.write(html)
    
    print(f"HTML timetable generated: {filename}")


def print_timetable_summary(timetable: Timetable):
    """Print a summary of the generated timetable"""
    print("\n" + "="*60)
    print(f"TIMETABLE SUMMARY FOR {timetable.school.name}")
    print("="*60)
    
    print(f"\nTotal Entries: {len(timetable.entries)}")
    print(f"Classes: {len(timetable.school.classes)}")
    print(f"Teachers: {len(timetable.school.teachers)}")
    print(f"Rooms: {len(timetable.school.rooms)}")
    
    # Teacher workload
    print("\n--- Teacher Workload ---")
    for teacher in timetable.school.teachers:
        schedule = timetable.get_teacher_schedule(teacher)
        print(f"{teacher.name}: {len(schedule)} hours/week")
    
    # Room utilization
    print("\n--- Room Utilization ---")
    for room in timetable.school.rooms:
        schedule = timetable.get_room_schedule(room)
        total_slots = len(timetable.school.time_slots)
        utilization = (len(schedule) / total_slots) * 100 if total_slots > 0 else 0
        print(f"{room.name}: {utilization:.1f}% ({len(schedule)}/{total_slots} slots)")
    
    print("\n" + "="*60)


def validate_timetable(timetable: Timetable) -> Dict[str, List[str]]:
    """Validate timetable and return any conflicts"""
    conflicts = {
        'teacher_conflicts': [],
        'room_conflicts': [],
        'class_conflicts': []
    }
    
    # Check for teacher conflicts
    teacher_slots = {}
    for entry in timetable.entries:
        key = (entry.teacher.id, entry.time_slot)
        if key in teacher_slots:
            conflicts['teacher_conflicts'].append(
                f"Teacher {entry.teacher.name} has conflict at {entry.time_slot}")
        else:
            teacher_slots[key] = entry
    
    # Check for room conflicts
    room_slots = {}
    for entry in timetable.entries:
        key = (entry.room.id, entry.time_slot)
        if key in room_slots:
            conflicts['room_conflicts'].append(
                f"Room {entry.room.name} has conflict at {entry.time_slot}")
        else:
            room_slots[key] = entry
    
    # Check for class conflicts
    class_slots = {}
    for entry in timetable.entries:
        key = (entry.class_obj.id, entry.time_slot)
        if key in class_slots:
            conflicts['class_conflicts'].append(
                f"Class {entry.class_obj.name} has conflict at {entry.time_slot}")
        else:
            class_slots[key] = entry
    
    return conflicts


def print_class_timetable(timetable: Timetable, class_name: str):
    """Print timetable for a specific class"""
    class_obj = next((c for c in timetable.school.classes if c.name == class_name), None)
    
    if not class_obj:
        print(f"Class {class_name} not found!")
        return
    
    schedule = timetable.get_class_schedule(class_obj)
    
    print(f"\n{'='*80}")
    print(f"TIMETABLE FOR {class_obj.name}")
    print(f"{'='*80}")
    
    # Organize by day
    schedule_by_day = {}
    for entry in schedule:
        day = entry.time_slot.day.name
        if day not in schedule_by_day:
            schedule_by_day[day] = []
        schedule_by_day[day].append(entry)
    
    # Print for each day
    for day in timetable.school.working_days:
        day_name = day.name
        print(f"\n{day_name}")
        print("-" * 80)
        
        if day_name in schedule_by_day:
            entries = sorted(schedule_by_day[day_name], key=lambda e: e.time_slot.period)
            for entry in entries:
                print(f"Period {entry.time_slot.period} ({entry.time_slot.start_time}-{entry.time_slot.end_time}): "
                      f"{entry.subject.name:20} | {entry.teacher.name:20} | {entry.room.name}")
        else:
            print("No classes scheduled")
    
    print(f"\n{'='*80}\n")
