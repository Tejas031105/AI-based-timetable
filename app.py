"""
Flask web application for AI-based timetable generator
"""
from flask import Flask, render_template, request, jsonify, send_file
import json
import os
from models import School, Class, Teacher, Subject, Room, DayOfWeek, SubjectType
from timetable_engine import TimetableGenerator
from utils import export_to_csv, export_to_json, generate_html_timetable

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'

# Global variable to store current school
current_school = None
current_timetable = None


@app.route('/')
def index():
    """Home page"""
    return render_template('index.html')


@app.route('/setup', methods=['GET'])
def setup():
    """Setup page for entering school data"""
    return render_template('setup.html')


@app.route('/api/create-school', methods=['POST'])
def create_school():
    """API endpoint to create a school"""
    global current_school
    
    try:
        data = request.json
        school_name = data.get('school_name', 'My School')
        periods_per_day = data.get('periods_per_day', 7)
        
        current_school = School(school_name)
        current_school.periods_per_day = periods_per_day
        current_school.generate_time_slots()
        
        return jsonify({'success': True, 'message': 'School created successfully'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})


@app.route('/api/add-teacher', methods=['POST'])
def add_teacher():
    """API endpoint to add a teacher"""
    global current_school
    
    if not current_school:
        return jsonify({'success': False, 'error': 'School not initialized'})
    
    try:
        data = request.json
        teacher = Teacher(
            id=data['id'],
            name=data['name'],
            subjects=[],
            max_hours_per_day=data.get('max_hours_per_day', 6),
            max_hours_per_week=data.get('max_hours_per_week', 25)
        )
        current_school.add_teacher(teacher)
        
        return jsonify({'success': True, 'message': f'Teacher {teacher.name} added'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})


@app.route('/api/add-subject', methods=['POST'])
def add_subject():
    """API endpoint to add a subject"""
    global current_school
    
    if not current_school:
        return jsonify({'success': False, 'error': 'School not initialized'})
    
    try:
        data = request.json
        subject = Subject(
            id=data['id'],
            name=data['name'],
            subject_type=SubjectType(data.get('subject_type', 'theory')),
            hours_per_week=data.get('hours_per_week', 5),
            requires_lab=data.get('requires_lab', False)
        )
        current_school.add_subject(subject)
        
        # Add subject to teachers if specified
        if 'teacher_ids' in data:
            for teacher_id in data['teacher_ids']:
                teacher = next((t for t in current_school.teachers if t.id == teacher_id), None)
                if teacher:
                    teacher.subjects.append(subject)
        
        return jsonify({'success': True, 'message': f'Subject {subject.name} added'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})


@app.route('/api/add-room', methods=['POST'])
def add_room():
    """API endpoint to add a room"""
    global current_school
    
    if not current_school:
        return jsonify({'success': False, 'error': 'School not initialized'})
    
    try:
        data = request.json
        room = Room(
            id=data['id'],
            name=data['name'],
            capacity=data.get('capacity', 40),
            is_lab=data.get('is_lab', False),
            room_type=data.get('room_type', 'classroom')
        )
        current_school.add_room(room)
        
        return jsonify({'success': True, 'message': f'Room {room.name} added'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})


@app.route('/api/add-class', methods=['POST'])
def add_class():
    """API endpoint to add a class"""
    global current_school
    
    if not current_school:
        return jsonify({'success': False, 'error': 'School not initialized'})
    
    try:
        data = request.json
        
        # Get subjects for this class
        subject_ids = data.get('subject_ids', [])
        subjects = [s for s in current_school.subjects if s.id in subject_ids]
        
        class_obj = Class(
            id=data['id'],
            name=data['name'],
            grade_level=data.get('grade_level', '10'),
            section=data.get('section', 'A'),
            num_students=data.get('num_students', 30),
            subjects=subjects
        )
        current_school.add_class(class_obj)
        
        return jsonify({'success': True, 'message': f'Class {class_obj.name} added'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})


@app.route('/api/generate', methods=['POST'])
def generate_timetable():
    """API endpoint to generate timetable"""
    global current_school, current_timetable
    
    if not current_school:
        return jsonify({'success': False, 'error': 'School not initialized'})
    
    try:
        generator = TimetableGenerator(current_school)
        current_timetable = generator.generate()
        
        # Export timetable
        timetable_data = current_timetable.export_to_dict()
        
        return jsonify({
            'success': True,
            'message': 'Timetable generated successfully',
            'timetable': timetable_data,
            'entry_count': len(current_timetable.entries)
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})


@app.route('/api/export/<format>')
def export_timetable(format):
    """Export timetable in various formats"""
    global current_timetable
    
    if not current_timetable:
        return jsonify({'success': False, 'error': 'No timetable generated'})
    
    try:
        if format == 'csv':
            filename = 'timetable.csv'
            export_to_csv(current_timetable, filename)
            return send_file(filename, as_attachment=True)
        elif format == 'json':
            filename = 'timetable.json'
            export_to_json(current_timetable, filename)
            return send_file(filename, as_attachment=True)
        elif format == 'html':
            filename = 'timetable.html'
            generate_html_timetable(current_timetable, filename)
            return send_file(filename, as_attachment=True)
        else:
            return jsonify({'success': False, 'error': 'Invalid format'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})


@app.route('/api/get-data', methods=['GET'])
def get_data():
    """Get current school data"""
    global current_school
    
    if not current_school:
        return jsonify({'success': False, 'error': 'School not initialized'})
    
    return jsonify({
        'success': True,
        'school_name': current_school.name,
        'teachers': [{'id': t.id, 'name': t.name} for t in current_school.teachers],
        'subjects': [{'id': s.id, 'name': s.name} for s in current_school.subjects],
        'rooms': [{'id': r.id, 'name': r.name} for r in current_school.rooms],
        'classes': [{'id': c.id, 'name': c.name} for c in current_school.classes]
    })


@app.route('/view')
def view_timetable():
    """View generated timetable"""
    global current_timetable
    
    if not current_timetable:
        return "No timetable generated yet. Please generate a timetable first."
    
    return render_template('view.html', timetable=current_timetable)


if __name__ == '__main__':
    # Create templates directory if it doesn't exist
    os.makedirs('templates', exist_ok=True)
    os.makedirs('static', exist_ok=True)
    
    print("Starting AI-based Timetable Generator Web Application...")
    print("Visit http://localhost:5000 in your browser")
    app.run(debug=True, host='0.0.0.0', port=5000)
