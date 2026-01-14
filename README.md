# AI-Based Timetable Generator for Schools and Colleges

An intelligent timetable scheduling system that uses constraint satisfaction algorithms and optimization techniques to generate conflict-free timetables for educational institutions.

## Features

- **Smart Scheduling**: Uses AI algorithms (Constraint Satisfaction Problem solving) to generate optimal timetables
- **Conflict Resolution**: Automatically handles teacher availability, room allocation, and time slot conflicts
- **Flexible Constraints**: Support for hard and soft constraints
- **Multiple Institution Types**: Works for both schools and colleges
- **Web Interface**: Easy-to-use web interface for input and visualization
- **Export Functionality**: Export timetables in various formats (CSV, JSON, HTML)

## Key Constraints Handled

### Hard Constraints (Must be satisfied)
- No teacher can teach multiple classes at the same time
- No classroom can be occupied by multiple classes simultaneously
- No class can have multiple subjects at the same time
- Teachers must teach their assigned subjects only
- Room capacity must accommodate the class size

### Soft Constraints (Optimization goals)
- Minimize gaps in teacher schedules
- Distribute classes evenly across days
- Prefer morning slots for certain subjects
- Consider teacher preferences for time slots
- Balance workload across days

## Installation

1. Install Python 3.8 or higher
2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### Running the Web Application

```bash
python app.py
```

Visit `http://localhost:5000` in your browser

### Using the Command Line

```bash
python main.py
```

### Programmatic Usage

```python
from timetable_engine import TimetableGenerator
from models import School, Teacher, Subject, Room

# Create your school/college
school = School("Example High School")

# Add teachers, subjects, rooms, classes
# ... (see examples/sample_data.py)

# Generate timetable
generator = TimetableGenerator(school)
timetable = generator.generate()

# Export results
timetable.export_to_csv("timetable.csv")
```

## Project Structure

```
ai-based-timetable/
├── models.py              # Data models (Teacher, Subject, Room, etc.)
├── timetable_engine.py    # Core AI scheduling engine
├── constraints.py         # Constraint definitions
├── app.py                 # Flask web application
├── main.py               # Command-line interface
├── templates/            # HTML templates
├── static/              # CSS, JS files
├── examples/            # Sample data and usage examples
└── utils.py             # Helper functions
```

## Algorithm

The system uses a combination of:
1. **Constraint Satisfaction Problem (CSP)** solving using backtracking
2. **Google OR-Tools** for optimization
3. **Genetic Algorithms** as a fallback for complex scenarios
4. **Heuristic-based ordering** for efficient search space exploration

## Contributing

Feel free to submit issues and enhancement requests!

## License

MIT License
