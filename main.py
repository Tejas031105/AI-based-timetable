"""
Command-line interface for generating timetables
Example usage demonstrating how to use the timetable generator
"""
from models import School, Class, Teacher, Subject, Room, DayOfWeek, SubjectType
from timetable_engine import TimetableGenerator
from utils import (export_to_csv, export_to_json, generate_html_timetable, 
                   print_timetable_summary, validate_timetable, print_class_timetable)


def create_sample_school():
    """Create a sample school with teachers, subjects, rooms, and classes"""
    
    # Create school
    school = School("Springfield High School")
    school.periods_per_day = 7
    school.generate_time_slots(start_time="09:00", period_duration=60)
    
    print("Creating sample school data...")
    
    # Add subjects
    math = Subject("MATH101", "Mathematics", SubjectType.THEORY, 5)
    physics = Subject("PHY101", "Physics", SubjectType.THEORY, 4)
    chemistry = Subject("CHEM101", "Chemistry", SubjectType.LAB, 4, requires_lab=True)
    english = Subject("ENG101", "English", SubjectType.THEORY, 5)
    history = Subject("HIST101", "History", SubjectType.THEORY, 3)
    cs = Subject("CS101", "Computer Science", SubjectType.LAB, 5, requires_lab=True)
    biology = Subject("BIO101", "Biology", SubjectType.LAB, 4, requires_lab=True)
    pe = Subject("PE101", "Physical Education", SubjectType.PRACTICAL, 2)
    
    subjects = [math, physics, chemistry, english, history, cs, biology, pe]
    for subject in subjects:
        school.add_subject(subject)
    
    # Add teachers
    teachers_data = [
        ("T001", "Dr. Smith", [math, physics]),
        ("T002", "Ms. Johnson", [english, history]),
        ("T003", "Prof. Williams", [chemistry, biology]),
        ("T004", "Mr. Brown", [cs]),
        ("T005", "Mrs. Davis", [math]),
        ("T006", "Dr. Miller", [physics]),
        ("T007", "Ms. Wilson", [english]),
        ("T008", "Mr. Moore", [pe]),
        ("T009", "Dr. Taylor", [chemistry]),
        ("T010", "Ms. Anderson", [biology]),
    ]
    
    for tid, name, teacher_subjects in teachers_data:
        teacher = Teacher(tid, name, teacher_subjects, max_hours_per_day=6, max_hours_per_week=25)
        school.add_teacher(teacher)
    
    # Add rooms
    rooms_data = [
        ("R101", "Room 101", 40, False),
        ("R102", "Room 102", 40, False),
        ("R103", "Room 103", 35, False),
        ("R104", "Room 104", 35, False),
        ("R105", "Room 105", 30, False),
        ("LAB1", "Chemistry Lab", 30, True),
        ("LAB2", "Computer Lab", 35, True),
        ("LAB3", "Biology Lab", 30, True),
        ("GYM", "Gymnasium", 60, False),
    ]
    
    for rid, name, capacity, is_lab in rooms_data:
        room = Room(rid, name, capacity, is_lab)
        school.add_room(room)
    
    # Add classes
    classes_data = [
        ("10A", "Grade 10-A", "10", "A", 35, [math, physics, chemistry, english, history, pe]),
        ("10B", "Grade 10-B", "10", "B", 38, [math, physics, chemistry, english, history, pe]),
        ("11A", "Grade 11-A", "11", "A", 32, [math, physics, cs, english, biology, pe]),
        ("11B", "Grade 11-B", "11", "B", 30, [math, chemistry, cs, english, biology, pe]),
    ]
    
    for cid, name, grade, section, num_students, class_subjects in classes_data:
        class_obj = Class(cid, name, grade, section, num_students, class_subjects)
        school.add_class(class_obj)
    
    print(f"✓ Created school with:")
    print(f"  - {len(school.subjects)} subjects")
    print(f"  - {len(school.teachers)} teachers")
    print(f"  - {len(school.rooms)} rooms")
    print(f"  - {len(school.classes)} classes")
    
    return school


def create_college_example():
    """Create a sample college with departments and courses"""
    
    # Create college
    college = School("Tech University - Computer Science Department")
    college.periods_per_day = 6
    college.generate_time_slots(start_time="09:00", period_duration=90)
    
    print("Creating sample college data...")
    
    # Add subjects/courses
    ds = Subject("CS201", "Data Structures", SubjectType.THEORY, 3)
    algo = Subject("CS202", "Algorithms", SubjectType.THEORY, 3)
    db = Subject("CS203", "Database Systems", SubjectType.LAB, 4, requires_lab=True)
    ai = Subject("CS301", "Artificial Intelligence", SubjectType.THEORY, 3)
    ml = Subject("CS302", "Machine Learning", SubjectType.LAB, 4, requires_lab=True)
    web = Subject("CS303", "Web Development", SubjectType.LAB, 3, requires_lab=True)
    
    subjects = [ds, algo, db, ai, ml, web]
    for subject in subjects:
        college.add_subject(subject)
    
    # Add professors
    professors_data = [
        ("P001", "Prof. Adams", [ds, algo]),
        ("P002", "Dr. Baker", [db]),
        ("P003", "Prof. Clark", [ai, ml]),
        ("P004", "Dr. Evans", [web]),
        ("P005", "Prof. Foster", [ds]),
    ]
    
    for pid, name, prof_subjects in professors_data:
        professor = Teacher(pid, name, prof_subjects, max_hours_per_day=4, max_hours_per_week=18)
        college.add_teacher(professor)
    
    # Add rooms
    rooms_data = [
        ("LH1", "Lecture Hall 1", 80, False),
        ("LH2", "Lecture Hall 2", 70, False),
        ("CL1", "Computer Lab 1", 40, True),
        ("CL2", "Computer Lab 2", 40, True),
        ("CL3", "Computer Lab 3", 35, True),
    ]
    
    for rid, name, capacity, is_lab in rooms_data:
        room = Room(rid, name, capacity, is_lab)
        college.add_room(room)
    
    # Add classes/sections
    classes_data = [
        ("CSE3A", "CSE 3rd Year - Section A", "3", "A", 45, [ds, algo, db]),
        ("CSE3B", "CSE 3rd Year - Section B", "3", "B", 40, [ds, algo, db]),
        ("CSE4A", "CSE 4th Year - Section A", "4", "A", 38, [ai, ml, web]),
    ]
    
    for cid, name, year, section, num_students, class_subjects in classes_data:
        class_obj = Class(cid, name, year, section, num_students, class_subjects)
        college.add_class(class_obj)
    
    print(f"✓ Created college with:")
    print(f"  - {len(college.subjects)} courses")
    print(f"  - {len(college.teachers)} professors")
    print(f"  - {len(college.rooms)} rooms/labs")
    print(f"  - {len(college.classes)} sections")
    
    return college


def main():
    """Main function to demonstrate timetable generation"""
    
    print("\n" + "="*70)
    print("AI-BASED TIMETABLE GENERATOR")
    print("="*70 + "\n")
    
    # Choose between school and college example
    print("Select an example:")
    print("1. High School Timetable")
    print("2. College/University Timetable")
    choice = input("\nEnter choice (1 or 2): ").strip()
    
    if choice == "2":
        institution = create_college_example()
    else:
        institution = create_sample_school()
    
    print("\n" + "-"*70)
    print("GENERATING TIMETABLE...")
    print("-"*70 + "\n")
    
    # Generate timetable
    generator = TimetableGenerator(institution)
    timetable = generator.generate()
    
    # Validate timetable
    conflicts = validate_timetable(timetable)
    if any(conflicts.values()):
        print("\n⚠ Warning: Some conflicts detected:")
        for conflict_type, conflict_list in conflicts.items():
            if conflict_list:
                print(f"\n{conflict_type}:")
                for conflict in conflict_list:
                    print(f"  - {conflict}")
    else:
        print("\n✓ No conflicts detected!")
    
    # Print summary
    print_timetable_summary(timetable)
    
    # Print timetable for first class
    if timetable.school.classes:
        first_class = timetable.school.classes[0]
        print_class_timetable(timetable, first_class.name)
    
    # Export timetable
    print("\nExporting timetable...")
    export_to_csv(timetable, "timetable.csv")
    export_to_json(timetable, "timetable.json")
    generate_html_timetable(timetable, "timetable.html")
    
    print("\n" + "="*70)
    print("DONE! Check the generated files:")
    print("  - timetable.csv  (for Excel/Sheets)")
    print("  - timetable.json (for data processing)")
    print("  - timetable.html (for viewing in browser)")
    print("="*70 + "\n")


if __name__ == "__main__":
    main()
