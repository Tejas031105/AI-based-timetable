"""
Data models for the AI-based timetable generator
"""
from typing import List, Dict, Set, Optional
from dataclasses import dataclass, field
from enum import Enum


class DayOfWeek(Enum):
    """Days of the week"""
    MONDAY = 0
    TUESDAY = 1
    WEDNESDAY = 2
    THURSDAY = 3
    FRIDAY = 4
    SATURDAY = 5


class SubjectType(Enum):
    """Types of subjects"""
    THEORY = "theory"
    LAB = "lab"
    PRACTICAL = "practical"
    ELECTIVE = "elective"


@dataclass
class TimeSlot:
    """Represents a time slot in the timetable"""
    day: DayOfWeek
    period: int  # Period number (1, 2, 3, etc.)
    start_time: str  # e.g., "09:00"
    end_time: str  # e.g., "10:00"
    
    def __hash__(self):
        return hash((self.day, self.period))
    
    def __eq__(self, other):
        if not isinstance(other, TimeSlot):
            return False
        return self.day == other.day and self.period == other.period
    
    def __str__(self):
        return f"{self.day.name} P{self.period} ({self.start_time}-{self.end_time})"


@dataclass
class Subject:
    """Represents a subject/course"""
    id: str
    name: str
    subject_type: SubjectType
    hours_per_week: int
    requires_lab: bool = False
    preferred_slots: List[TimeSlot] = field(default_factory=list)
    
    def __hash__(self):
        return hash(self.id)
    
    def __eq__(self, other):
        if not isinstance(other, Subject):
            return False
        return self.id == other.id


@dataclass
class Teacher:
    """Represents a teacher"""
    id: str
    name: str
    subjects: List[Subject]  # Subjects this teacher can teach
    max_hours_per_day: int = 6
    max_hours_per_week: int = 25
    unavailable_slots: List[TimeSlot] = field(default_factory=list)
    preferred_slots: List[TimeSlot] = field(default_factory=list)
    
    def __hash__(self):
        return hash(self.id)
    
    def __eq__(self, other):
        if not isinstance(other, Teacher):
            return False
        return self.id == other.id
    
    def can_teach(self, subject: Subject) -> bool:
        """Check if teacher can teach this subject"""
        return subject in self.subjects


@dataclass
class Room:
    """Represents a classroom or lab"""
    id: str
    name: str
    capacity: int
    is_lab: bool = False
    room_type: str = "classroom"  # classroom, lab, auditorium, etc.
    
    def __hash__(self):
        return hash(self.id)
    
    def __eq__(self, other):
        if not isinstance(other, Room):
            return False
        return self.id == other.id


@dataclass
class Class:
    """Represents a class/section (e.g., Grade 10-A, CSE-3rd Year)"""
    id: str
    name: str
    grade_level: str  # e.g., "10", "BSc-1", "MSc-2"
    section: str  # e.g., "A", "B"
    num_students: int
    subjects: List[Subject]
    
    def __hash__(self):
        return hash(self.id)
    
    def __eq__(self, other):
        if not isinstance(other, Class):
            return False
        return self.id == other.id


@dataclass
class TimeTableEntry:
    """Represents a single entry in the timetable"""
    time_slot: TimeSlot
    class_obj: Class
    subject: Subject
    teacher: Teacher
    room: Room
    
    def __str__(self):
        return f"{self.time_slot}: {self.class_obj.name} - {self.subject.name} ({self.teacher.name}) @ {self.room.name}"


@dataclass
class School:
    """Represents the entire school/college"""
    name: str
    classes: List[Class] = field(default_factory=list)
    teachers: List[Teacher] = field(default_factory=list)
    subjects: List[Subject] = field(default_factory=list)
    rooms: List[Room] = field(default_factory=list)
    time_slots: List[TimeSlot] = field(default_factory=list)
    
    # School settings
    periods_per_day: int = 7
    working_days: List[DayOfWeek] = field(default_factory=lambda: [
        DayOfWeek.MONDAY, DayOfWeek.TUESDAY, DayOfWeek.WEDNESDAY,
        DayOfWeek.THURSDAY, DayOfWeek.FRIDAY
    ])
    
    def add_class(self, class_obj: Class):
        """Add a class to the school"""
        self.classes.append(class_obj)
    
    def add_teacher(self, teacher: Teacher):
        """Add a teacher to the school"""
        self.teachers.append(teacher)
    
    def add_subject(self, subject: Subject):
        """Add a subject to the school"""
        self.subjects.append(subject)
    
    def add_room(self, room: Room):
        """Add a room to the school"""
        self.rooms.append(room)
    
    def generate_time_slots(self, start_time: str = "09:00", period_duration: int = 60):
        """Generate time slots based on periods per day and working days"""
        self.time_slots = []
        for day in self.working_days:
            for period in range(1, self.periods_per_day + 1):
                # Calculate start and end times
                start_hour = int(start_time.split(":")[0])
                start_minute = int(start_time.split(":")[1])
                
                # Add period offset
                total_minutes = start_minute + (period - 1) * period_duration
                period_start_hour = start_hour + total_minutes // 60
                period_start_minute = total_minutes % 60
                
                period_end_hour = period_start_hour + period_duration // 60
                period_end_minute = period_start_minute + period_duration % 60
                if period_end_minute >= 60:
                    period_end_hour += 1
                    period_end_minute -= 60
                
                start = f"{period_start_hour:02d}:{period_start_minute:02d}"
                end = f"{period_end_hour:02d}:{period_end_minute:02d}"
                
                slot = TimeSlot(day, period, start, end)
                self.time_slots.append(slot)


class Timetable:
    """Represents a complete timetable solution"""
    
    def __init__(self, school: School):
        self.school = school
        self.entries: List[TimeTableEntry] = []
        self.schedule: Dict[str, Dict[TimeSlot, TimeTableEntry]] = {}
        
    def add_entry(self, entry: TimeTableEntry):
        """Add an entry to the timetable"""
        self.entries.append(entry)
        
        # Update schedule dictionary for quick lookup
        class_id = entry.class_obj.id
        if class_id not in self.schedule:
            self.schedule[class_id] = {}
        self.schedule[class_id][entry.time_slot] = entry
    
    def get_class_schedule(self, class_obj: Class) -> List[TimeTableEntry]:
        """Get all entries for a specific class"""
        return [e for e in self.entries if e.class_obj == class_obj]
    
    def get_teacher_schedule(self, teacher: Teacher) -> List[TimeTableEntry]:
        """Get all entries for a specific teacher"""
        return [e for e in self.entries if e.teacher == teacher]
    
    def get_room_schedule(self, room: Room) -> List[TimeTableEntry]:
        """Get all entries for a specific room"""
        return [e for e in self.entries if e.room == room]
    
    def is_teacher_busy(self, teacher: Teacher, time_slot: TimeSlot) -> bool:
        """Check if teacher is busy at given time slot"""
        return any(e.teacher == teacher and e.time_slot == time_slot for e in self.entries)
    
    def is_room_occupied(self, room: Room, time_slot: TimeSlot) -> bool:
        """Check if room is occupied at given time slot"""
        return any(e.room == room and e.time_slot == time_slot for e in self.entries)
    
    def is_class_busy(self, class_obj: Class, time_slot: TimeSlot) -> bool:
        """Check if class is busy at given time slot"""
        return any(e.class_obj == class_obj and e.time_slot == time_slot for e in self.entries)
    
    def export_to_dict(self) -> Dict:
        """Export timetable to dictionary format"""
        result = {}
        for class_obj in self.school.classes:
            class_schedule = self.get_class_schedule(class_obj)
            result[class_obj.name] = {}
            
            for entry in class_schedule:
                day_name = entry.time_slot.day.name
                if day_name not in result[class_obj.name]:
                    result[class_obj.name][day_name] = {}
                
                period = f"Period {entry.time_slot.period}"
                result[class_obj.name][day_name][period] = {
                    "subject": entry.subject.name,
                    "teacher": entry.teacher.name,
                    "room": entry.room.name,
                    "time": f"{entry.time_slot.start_time}-{entry.time_slot.end_time}"
                }
        
        return result
    
    def __str__(self):
        return f"Timetable with {len(self.entries)} entries for {self.school.name}"
