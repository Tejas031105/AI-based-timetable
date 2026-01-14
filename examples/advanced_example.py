"""
Advanced example demonstrating custom constraints and optimization
"""
from models import School, Class, Teacher, Subject, Room, TimeSlot, DayOfWeek, SubjectType
from timetable_engine import TimetableGenerator
from constraints import Constraint, ConstraintManager
from utils import print_timetable_summary, generate_html_timetable


class NoAfternoonLabsConstraint(Constraint):
    """Custom constraint: No lab classes after period 4"""
    
    def __init__(self):
        super().__init__(weight=20.0)
        self.is_hard = False  # Soft constraint
    
    def is_satisfied(self, entry, existing_entries):
        if entry.subject.requires_lab and entry.time_slot.period > 4:
            return False
        return True
    
    def get_violation_score(self, entry, existing_entries):
        if not self.is_satisfied(entry, existing_entries):
            return self.weight
        return 0.0


class SameDaySubjectsConstraint(Constraint):
    """Custom constraint: Try to schedule same subject on same days"""
    
    def __init__(self):
        super().__init__(weight=5.0)
        self.is_hard = False
    
    def get_violation_score(self, entry, existing_entries):
        # This is a complex constraint - simplified version
        return 0.0  # Placeholder implementation


def advanced_example():
    """Advanced timetable generation with custom constraints"""
    
    print("Advanced Timetable Generation Example")
    print("=" * 60)
    
    # Create school
    school = School("Advanced High School")
    school.periods_per_day = 8
    school.generate_time_slots(start_time="08:00", period_duration=45)
    
    # Add subjects
    subjects = [
        Subject("MATH", "Advanced Mathematics", SubjectType.THEORY, 6),
        Subject("PHYS", "Physics", SubjectType.LAB, 5, requires_lab=True),
        Subject("CHEM", "Chemistry", SubjectType.LAB, 5, requires_lab=True),
        Subject("CS", "Computer Science", SubjectType.LAB, 6, requires_lab=True),
        Subject("ENG", "English Literature", SubjectType.THEORY, 5),
        Subject("HIST", "History", SubjectType.THEORY, 3),
    ]
    
    for subject in subjects:
        school.add_subject(subject)
    
    # Add teachers with specific unavailability
    teachers = [
        Teacher("T1", "Dr. Anderson", [subjects[0]], max_hours_per_day=5),
        Teacher("T2", "Prof. Brown", [subjects[1]], max_hours_per_day=6),
        Teacher("T3", "Dr. Clark", [subjects[2]], max_hours_per_day=6),
        Teacher("T4", "Ms. Davis", [subjects[3]], max_hours_per_day=7),
        Teacher("T5", "Mr. Evans", [subjects[4]], max_hours_per_day=6),
        Teacher("T6", "Dr. Foster", [subjects[5]], max_hours_per_day=4),
    ]
    
    # Set unavailable slots for some teachers
    teachers[0].unavailable_slots = [
        TimeSlot(DayOfWeek.MONDAY, 1, "08:00", "08:45"),
        TimeSlot(DayOfWeek.FRIDAY, 8, "14:15", "15:00"),
    ]
    
    for teacher in teachers:
        school.add_teacher(teacher)
    
    # Add rooms
    rooms = [
        Room("R101", "Classroom 101", 40),
        Room("R102", "Classroom 102", 40),
        Room("LAB1", "Physics Lab", 30, is_lab=True),
        Room("LAB2", "Chemistry Lab", 30, is_lab=True),
        Room("LAB3", "Computer Lab", 35, is_lab=True),
    ]
    
    for room in rooms:
        school.add_room(room)
    
    # Add classes
    classes = [
        Class("12A", "Grade 12-A", "12", "A", 38, subjects[:4]),
        Class("12B", "Grade 12-B", "12", "B", 35, subjects[1:]),
    ]
    
    for class_obj in classes:
        school.add_class(class_obj)
    
    # Create generator and add custom constraints
    print("\nGenerating timetable with custom constraints...")
    generator = TimetableGenerator(school)
    
    # Add custom constraints
    generator.constraint_manager.add_soft_constraint(NoAfternoonLabsConstraint())
    generator.constraint_manager.add_soft_constraint(SameDaySubjectsConstraint())
    
    # Generate timetable
    timetable = generator.generate()
    
    # Optimize
    print("\nOptimizing timetable...")
    generator.optimize()
    
    # Display results
    print_timetable_summary(timetable)
    
    # Export
    generate_html_timetable(timetable, "advanced_timetable.html")
    print("\n✓ Advanced timetable generated: advanced_timetable.html")


if __name__ == "__main__":
    advanced_example()
