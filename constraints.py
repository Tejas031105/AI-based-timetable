"""
Constraint definitions for timetable generation
"""
from typing import List, Dict, Set
from models import TimeTableEntry, Teacher, Room, Class, TimeSlot, Subject, School


class Constraint:
    """Base class for constraints"""
    
    def __init__(self, weight: float = 1.0):
        self.weight = weight
        self.is_hard = True  # Hard constraints must be satisfied
    
    def is_satisfied(self, entry: TimeTableEntry, existing_entries: List[TimeTableEntry]) -> bool:
        """Check if constraint is satisfied"""
        raise NotImplementedError
    
    def get_violation_score(self, entry: TimeTableEntry, existing_entries: List[TimeTableEntry]) -> float:
        """Return a score representing constraint violation (0 = no violation)"""
        return 0.0 if self.is_satisfied(entry, existing_entries) else self.weight


class NoTeacherConflict(Constraint):
    """Teacher cannot teach multiple classes at the same time"""
    
    def __init__(self):
        super().__init__(weight=100.0)
        self.is_hard = True
    
    def is_satisfied(self, entry: TimeTableEntry, existing_entries: List[TimeTableEntry]) -> bool:
        for existing in existing_entries:
            if (existing.teacher == entry.teacher and 
                existing.time_slot == entry.time_slot and
                existing != entry):
                return False
        return True


class NoRoomConflict(Constraint):
    """Room cannot be used by multiple classes at the same time"""
    
    def __init__(self):
        super().__init__(weight=100.0)
        self.is_hard = True
    
    def is_satisfied(self, entry: TimeTableEntry, existing_entries: List[TimeTableEntry]) -> bool:
        for existing in existing_entries:
            if (existing.room == entry.room and 
                existing.time_slot == entry.time_slot and
                existing != entry):
                return False
        return True


class NoClassConflict(Constraint):
    """Class cannot have multiple subjects at the same time"""
    
    def __init__(self):
        super().__init__(weight=100.0)
        self.is_hard = True
    
    def is_satisfied(self, entry: TimeTableEntry, existing_entries: List[TimeTableEntry]) -> bool:
        for existing in existing_entries:
            if (existing.class_obj == entry.class_obj and 
                existing.time_slot == entry.time_slot and
                existing != entry):
                return False
        return True


class TeacherQualification(Constraint):
    """Teacher must be qualified to teach the subject"""
    
    def __init__(self):
        super().__init__(weight=100.0)
        self.is_hard = True
    
    def is_satisfied(self, entry: TimeTableEntry, existing_entries: List[TimeTableEntry]) -> bool:
        return entry.teacher.can_teach(entry.subject)


class RoomCapacity(Constraint):
    """Room must have sufficient capacity for the class"""
    
    def __init__(self):
        super().__init__(weight=100.0)
        self.is_hard = True
    
    def is_satisfied(self, entry: TimeTableEntry, existing_entries: List[TimeTableEntry]) -> bool:
        return entry.room.capacity >= entry.class_obj.num_students


class LabRequirement(Constraint):
    """Lab subjects must be scheduled in lab rooms"""
    
    def __init__(self):
        super().__init__(weight=100.0)
        self.is_hard = True
    
    def is_satisfied(self, entry: TimeTableEntry, existing_entries: List[TimeTableEntry]) -> bool:
        if entry.subject.requires_lab:
            return entry.room.is_lab
        return True


class TeacherAvailability(Constraint):
    """Teacher must be available at the scheduled time"""
    
    def __init__(self):
        super().__init__(weight=100.0)
        self.is_hard = True
    
    def is_satisfied(self, entry: TimeTableEntry, existing_entries: List[TimeTableEntry]) -> bool:
        return entry.time_slot not in entry.teacher.unavailable_slots


class TeacherMaxHoursPerDay(Constraint):
    """Teacher should not exceed maximum hours per day"""
    
    def __init__(self):
        super().__init__(weight=50.0)
        self.is_hard = False  # Soft constraint
    
    def is_satisfied(self, entry: TimeTableEntry, existing_entries: List[TimeTableEntry]) -> bool:
        # Count hours for this teacher on this day
        day = entry.time_slot.day
        hours = sum(1 for e in existing_entries 
                   if e.teacher == entry.teacher and e.time_slot.day == day)
        hours += 1  # Include current entry
        return hours <= entry.teacher.max_hours_per_day
    
    def get_violation_score(self, entry: TimeTableEntry, existing_entries: List[TimeTableEntry]) -> float:
        day = entry.time_slot.day
        hours = sum(1 for e in existing_entries 
                   if e.teacher == entry.teacher and e.time_slot.day == day)
        hours += 1
        if hours <= entry.teacher.max_hours_per_day:
            return 0.0
        return self.weight * (hours - entry.teacher.max_hours_per_day)


class MinimizeTeacherGaps(Constraint):
    """Minimize gaps in teacher's schedule"""
    
    def __init__(self):
        super().__init__(weight=10.0)
        self.is_hard = False  # Soft constraint
    
    def is_satisfied(self, entry: TimeTableEntry, existing_entries: List[TimeTableEntry]) -> bool:
        # This is a soft constraint, so we don't enforce strict satisfaction
        return True
    
    def get_violation_score(self, entry: TimeTableEntry, existing_entries: List[TimeTableEntry]) -> float:
        # Count gaps in teacher's schedule for this day
        day = entry.time_slot.day
        teacher_slots_today = [e.time_slot.period for e in existing_entries 
                               if e.teacher == entry.teacher and e.time_slot.day == day]
        teacher_slots_today.append(entry.time_slot.period)
        teacher_slots_today.sort()
        
        if len(teacher_slots_today) <= 1:
            return 0.0
        
        # Count gaps
        gaps = 0
        for i in range(len(teacher_slots_today) - 1):
            gap = teacher_slots_today[i + 1] - teacher_slots_today[i] - 1
            if gap > 0:
                gaps += gap
        
        return self.weight * gaps


class EvenDistribution(Constraint):
    """Distribute classes evenly across days"""
    
    def __init__(self):
        super().__init__(weight=5.0)
        self.is_hard = False  # Soft constraint
    
    def is_satisfied(self, entry: TimeTableEntry, existing_entries: List[TimeTableEntry]) -> bool:
        return True
    
    def get_violation_score(self, entry: TimeTableEntry, existing_entries: List[TimeTableEntry]) -> float:
        # Count classes per day for this class
        day_counts = {}
        for e in existing_entries:
            if e.class_obj == entry.class_obj:
                day = e.time_slot.day
                day_counts[day] = day_counts.get(day, 0) + 1
        
        day = entry.time_slot.day
        day_counts[day] = day_counts.get(day, 0) + 1
        
        if len(day_counts) == 0:
            return 0.0
        
        # Calculate standard deviation
        mean = sum(day_counts.values()) / len(day_counts)
        variance = sum((count - mean) ** 2 for count in day_counts.values()) / len(day_counts)
        
        return self.weight * variance


class PreferredTimeSlots(Constraint):
    """Prefer certain time slots for subjects or teachers"""
    
    def __init__(self):
        super().__init__(weight=3.0)
        self.is_hard = False  # Soft constraint
    
    def is_satisfied(self, entry: TimeTableEntry, existing_entries: List[TimeTableEntry]) -> bool:
        return True
    
    def get_violation_score(self, entry: TimeTableEntry, existing_entries: List[TimeTableEntry]) -> float:
        score = 0.0
        
        # Check teacher preferences
        if entry.teacher.preferred_slots and entry.time_slot not in entry.teacher.preferred_slots:
            score += self.weight
        
        # Check subject preferences (e.g., morning for heavy subjects)
        if entry.subject.preferred_slots and entry.time_slot not in entry.subject.preferred_slots:
            score += self.weight
        
        return score


class ConstraintManager:
    """Manages all constraints for the timetable"""
    
    def __init__(self):
        self.hard_constraints: List[Constraint] = []
        self.soft_constraints: List[Constraint] = []
        self._initialize_default_constraints()
    
    def _initialize_default_constraints(self):
        """Initialize default constraints"""
        # Hard constraints
        self.hard_constraints = [
            NoTeacherConflict(),
            NoRoomConflict(),
            NoClassConflict(),
            TeacherQualification(),
            RoomCapacity(),
            LabRequirement(),
            TeacherAvailability()
        ]
        
        # Soft constraints
        self.soft_constraints = [
            TeacherMaxHoursPerDay(),
            MinimizeTeacherGaps(),
            EvenDistribution(),
            PreferredTimeSlots()
        ]
    
    def check_hard_constraints(self, entry: TimeTableEntry, existing_entries: List[TimeTableEntry]) -> bool:
        """Check if all hard constraints are satisfied"""
        for constraint in self.hard_constraints:
            if not constraint.is_satisfied(entry, existing_entries):
                return False
        return True
    
    def calculate_soft_constraint_score(self, entry: TimeTableEntry, existing_entries: List[TimeTableEntry]) -> float:
        """Calculate total violation score for soft constraints"""
        total_score = 0.0
        for constraint in self.soft_constraints:
            total_score += constraint.get_violation_score(entry, existing_entries)
        return total_score
    
    def add_hard_constraint(self, constraint: Constraint):
        """Add a custom hard constraint"""
        constraint.is_hard = True
        self.hard_constraints.append(constraint)
    
    def add_soft_constraint(self, constraint: Constraint):
        """Add a custom soft constraint"""
        constraint.is_hard = False
        self.soft_constraints.append(constraint)
