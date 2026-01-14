// JavaScript for AI Timetable Generator

// Store teachers, subjects, rooms, and classes
let teachers = [];
let subjects = [];
let rooms = [];
let classes = [];

// Initialize school
document.getElementById('school-form')?.addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const schoolName = document.getElementById('school-name').value;
    const periodsPerDay = document.getElementById('periods-per-day').value;
    
    try {
        const response = await fetch('/api/create-school', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                school_name: schoolName,
                periods_per_day: parseInt(periodsPerDay)
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            showMessage('School created successfully!', 'success');
        } else {
            showMessage('Error: ' + data.error, 'error');
        }
    } catch (error) {
        showMessage('Network error: ' + error, 'error');
    }
});

// Add teacher
document.getElementById('teacher-form')?.addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const teacherData = {
        id: document.getElementById('teacher-id').value,
        name: document.getElementById('teacher-name').value,
        max_hours_per_day: parseInt(document.getElementById('teacher-max-hours').value)
    };
    
    try {
        const response = await fetch('/api/add-teacher', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(teacherData)
        });
        
        const data = await response.json();
        
        if (data.success) {
            teachers.push(teacherData);
            updateTeachersList();
            document.getElementById('teacher-form').reset();
            showMessage('Teacher added successfully!', 'success');
        } else {
            showMessage('Error: ' + data.error, 'error');
        }
    } catch (error) {
        showMessage('Network error: ' + error, 'error');
    }
});

// Add subject
document.getElementById('subject-form')?.addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const subjectData = {
        id: document.getElementById('subject-id').value,
        name: document.getElementById('subject-name').value,
        hours_per_week: parseInt(document.getElementById('subject-hours').value),
        subject_type: document.getElementById('subject-type').value,
        requires_lab: document.getElementById('requires-lab').checked
    };
    
    try {
        const response = await fetch('/api/add-subject', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(subjectData)
        });
        
        const data = await response.json();
        
        if (data.success) {
            subjects.push(subjectData);
            updateSubjectsList();
            document.getElementById('subject-form').reset();
            showMessage('Subject added successfully!', 'success');
        } else {
            showMessage('Error: ' + data.error, 'error');
        }
    } catch (error) {
        showMessage('Network error: ' + error, 'error');
    }
});

// Add room
document.getElementById('room-form')?.addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const roomData = {
        id: document.getElementById('room-id').value,
        name: document.getElementById('room-name').value,
        capacity: parseInt(document.getElementById('room-capacity').value),
        is_lab: document.getElementById('is-lab').checked
    };
    
    try {
        const response = await fetch('/api/add-room', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(roomData)
        });
        
        const data = await response.json();
        
        if (data.success) {
            rooms.push(roomData);
            updateRoomsList();
            document.getElementById('room-form').reset();
            showMessage('Room added successfully!', 'success');
        } else {
            showMessage('Error: ' + data.error, 'error');
        }
    } catch (error) {
        showMessage('Network error: ' + error, 'error');
    }
});

// Add class
document.getElementById('class-form')?.addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const classData = {
        id: document.getElementById('class-id').value,
        name: document.getElementById('class-name').value,
        num_students: parseInt(document.getElementById('class-students').value),
        subject_ids: subjects.map(s => s.id) // Assign all subjects
    };
    
    try {
        const response = await fetch('/api/add-class', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(classData)
        });
        
        const data = await response.json();
        
        if (data.success) {
            classes.push(classData);
            updateClassesList();
            document.getElementById('class-form').reset();
            showMessage('Class added successfully!', 'success');
        } else {
            showMessage('Error: ' + data.error, 'error');
        }
    } catch (error) {
        showMessage('Network error: ' + error, 'error');
    }
});

// Generate timetable
document.getElementById('generate-btn')?.addEventListener('click', async () => {
    const resultDiv = document.getElementById('result');
    resultDiv.innerHTML = '<div class="loading"></div> Generating timetable... This may take a moment.';
    
    try {
        const response = await fetch('/api/generate', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' }
        });
        
        const data = await response.json();
        
        if (data.success) {
            resultDiv.innerHTML = `
                <div class="message message-success">
                    <h3>✓ Timetable Generated Successfully!</h3>
                    <p>Total entries: ${data.entry_count}</p>
                    <div style="margin-top: 20px;">
                        <a href="/view" class="btn btn-primary">View Timetable</a>
                        <a href="/api/export/html" class="btn btn-secondary">Download HTML</a>
                        <a href="/api/export/csv" class="btn btn-secondary">Download CSV</a>
                        <a href="/api/export/json" class="btn btn-secondary">Download JSON</a>
                    </div>
                </div>
            `;
        } else {
            resultDiv.innerHTML = `
                <div class="message message-error">
                    <h3>✗ Error Generating Timetable</h3>
                    <p>${data.error}</p>
                    <p>Try adding more teachers, rooms, or adjusting constraints.</p>
                </div>
            `;
        }
    } catch (error) {
        resultDiv.innerHTML = `
            <div class="message message-error">
                <h3>✗ Network Error</h3>
                <p>${error}</p>
            </div>
        `;
    }
});

// Update lists
function updateTeachersList() {
    const list = document.getElementById('teachers-list');
    if (!list) return;
    
    list.innerHTML = '<h4>Added Teachers:</h4>';
    teachers.forEach(teacher => {
        list.innerHTML += `<div class="list-item">${teacher.name} (ID: ${teacher.id})</div>`;
    });
}

function updateSubjectsList() {
    const list = document.getElementById('subjects-list');
    if (!list) return;
    
    list.innerHTML = '<h4>Added Subjects:</h4>';
    subjects.forEach(subject => {
        list.innerHTML += `<div class="list-item">${subject.name} - ${subject.hours_per_week} hrs/week</div>`;
    });
}

function updateRoomsList() {
    const list = document.getElementById('rooms-list');
    if (!list) return;
    
    list.innerHTML = '<h4>Added Rooms:</h4>';
    rooms.forEach(room => {
        const labTag = room.is_lab ? ' [LAB]' : '';
        list.innerHTML += `<div class="list-item">${room.name} - Capacity: ${room.capacity}${labTag}</div>`;
    });
}

function updateClassesList() {
    const list = document.getElementById('classes-list');
    if (!list) return;
    
    list.innerHTML = '<h4>Added Classes:</h4>';
    classes.forEach(cls => {
        list.innerHTML += `<div class="list-item">${cls.name} - ${cls.num_students} students</div>`;
    });
}

// Show message
function showMessage(message, type) {
    // You can implement a toast notification here
    console.log(`[${type.toUpperCase()}] ${message}`);
}

// Load existing data on page load
window.addEventListener('DOMContentLoaded', async () => {
    try {
        const response = await fetch('/api/get-data');
        const data = await response.json();
        
        if (data.success) {
            teachers = data.teachers || [];
            subjects = data.subjects || [];
            rooms = data.rooms || [];
            classes = data.classes || [];
            
            updateTeachersList();
            updateSubjectsList();
            updateRoomsList();
            updateClassesList();
        }
    } catch (error) {
        console.log('No existing data to load');
    }
});
