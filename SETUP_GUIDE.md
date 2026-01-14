# Installation and Setup Guide

## Prerequisites

- Python 3.8 or higher
- pip (Python package installer)

## Installation Steps

### 1. Install Python Dependencies

Open a terminal/command prompt and navigate to the project directory:

```bash
cd "c:\Users\SURIYATEJA\Desktop\ai based timetable"
```

Install required packages:

```bash
pip install -r requirements.txt
```

### 2. Verify Installation

Check if all packages are installed:

```bash
pip list
```

You should see: flask, numpy, pandas, matplotlib, seaborn, ortools, python-constraint

## Usage Options

### Option 1: Web Application (Recommended)

1. Start the Flask web server:
```bash
python app.py
```

2. Open your browser and go to:
```
http://localhost:5000
```

3. Follow the on-screen instructions to:
   - Enter school information
   - Add teachers, subjects, rooms, and classes
   - Generate the timetable
   - View and export results

### Option 2: Command-Line Interface

Run the main script with pre-configured examples:

```bash
python main.py
```

This will:
- Prompt you to choose between school or college example
- Generate a timetable with sample data
- Export to CSV, JSON, and HTML formats

### Option 3: Quick Start Example

For a minimal working example:

```bash
python examples/quick_start.py
```

This creates a simple timetable with minimal setup.

### Option 4: Advanced Example

For custom constraints and optimization:

```bash
python examples/advanced_example.py
```

## Customization

### Creating Your Own Timetable

Edit the code or use the web interface to:

1. **Add Teachers**: Define teacher IDs, names, and subjects they can teach
2. **Add Subjects**: Specify subject names, hours per week, and type (theory/lab)
3. **Add Rooms**: Define rooms with capacity and lab status
4. **Add Classes**: Create classes with student count and assigned subjects
5. **Generate**: Run the generator to create the timetable

### Custom Constraints

Create custom constraints by extending the `Constraint` class in `constraints.py`:

```python
class MyCustomConstraint(Constraint):
    def __init__(self):
        super().__init__(weight=10.0)
        self.is_hard = False  # or True for mandatory constraints
    
    def is_satisfied(self, entry, existing_entries):
        # Your logic here
        return True
    
    def get_violation_score(self, entry, existing_entries):
        # Calculate penalty
        return 0.0
```

## Troubleshooting

### Issue: ImportError or ModuleNotFoundError

**Solution**: Reinstall dependencies
```bash
pip install -r requirements.txt --upgrade
```

### Issue: Port 5000 already in use

**Solution**: Change the port in `app.py`:
```python
app.run(debug=True, host='0.0.0.0', port=5001)  # Use different port
```

### Issue: No timetable generated (fails)

**Possible causes**:
- Insufficient teachers for subjects
- Insufficient rooms
- Too many constraints
- Not enough time slots

**Solutions**:
- Add more teachers who can teach the subjects
- Add more rooms
- Reduce the number of classes or subjects
- Increase periods per day

### Issue: Timetable has conflicts

**Solution**: Run validation:
```python
from utils import validate_timetable
conflicts = validate_timetable(timetable)
print(conflicts)
```

## Output Formats

### CSV Format
- Opens in Excel/Google Sheets
- Columns: Class, Day, Period, Time, Subject, Teacher, Room

### JSON Format
- Structured data for processing
- Hierarchical format: Class → Day → Period → Details

### HTML Format
- Visual timetable in browser
- Print-friendly format
- Color-coded entries

## Performance Tips

1. **For large institutions** (50+ classes):
   - Increase `max_iterations` in `TimetableGenerator`
   - Use more powerful constraint solving (OR-Tools)
   - Consider splitting into departments

2. **To improve quality**:
   - Add more rooms than classes
   - Ensure teacher-subject coverage ratio > 1.5
   - Balance workload across teachers

3. **To speed up generation**:
   - Reduce soft constraints
   - Use simpler constraint checking
   - Limit genetic algorithm generations

## Support

For issues or questions:
- Check the README.md for detailed documentation
- Review example code in `examples/` folder
- Examine constraint definitions in `constraints.py`

## Next Steps

After successful setup:
1. Explore the web interface
2. Try the example scripts
3. Customize for your institution
4. Add custom constraints if needed
5. Export and use your timetable!
