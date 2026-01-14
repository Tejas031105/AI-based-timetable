"""
Quick start example - Simple school timetable generation
This is a minimal example to get started quickly
"""
from models import School, Class, Teacher, Subject, Room, SubjectType
from timetable_engine import TimetableGenerator
from utils import print_class_timetable, generate_html_timetable


def quick_start():
    """Quick example with minimal setup"""
    
    # 1. Create a school
    school = School("My School")
    school.periods_per_day = 6
    school.generate_time_slots()
    
    # 2. Add some subjects
    math = Subject("MATH", "Mathematics", SubjectType.THEORY, 4)
    english = Subject("ENG", "English", SubjectType.THEORY, 4)
    science = Subject("SCI", "Science", SubjectType.THEORY, 3)
    
    school.add_subject(math)
    school.add_subject(english)
    school.add_subject(science)
    
    # 3. Add teachers
    teacher1 = Teacher("T1", "Mr. Smith", [math, science])
    teacher2 = Teacher("T2", "Ms. Johnson", [english])
    
    school.add_teacher(teacher1)
    school.add_teacher(teacher2)
    
    # 4. Add rooms
    room1 = Room("R1", "Room 1", 30)
    room2 = Room("R2", "Room 2", 30)
    
    school.add_room(room1)
    school.add_room(room2)
    
    # 5. Add a class
    class1 = Class("C1", "Grade 10-A", "10", "A", 25, [math, english, science])
    school.add_class(class1)
    
    # 6. Generate timetable
    print("Generating timetable...")
    generator = TimetableGenerator(school)
    timetable = generator.generate()
    
    # 7. View results
    print_class_timetable(timetable, "Grade 10-A")
    generate_html_timetable(timetable, "quick_timetable.html")
    
    print("\n✓ Done! Open 'quick_timetable.html' to view the timetable")


if __name__ == "__main__":
    quick_start()
