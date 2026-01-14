"""
AI-based timetable generation engine using constraint satisfaction
"""
import random
from typing import List, Dict, Set, Optional, Tuple
from models import School, Timetable, TimeTableEntry, Class, Subject, Teacher, Room, TimeSlot
from constraints import ConstraintManager
import copy


class TimetableGenerator:
    """Main engine for generating timetables using AI algorithms"""
    
    def __init__(self, school: School):
        self.school = school
        self.constraint_manager = ConstraintManager()
        self.timetable = Timetable(school)
        self.max_iterations = 10000
        self.max_backtrack = 100
        
    def generate(self) -> Timetable:
        """
        Generate a timetable using backtracking with constraint satisfaction
        """
        print(f"Generating timetable for {self.school.name}...")
        print(f"Classes: {len(self.school.classes)}, Teachers: {len(self.school.teachers)}, Rooms: {len(self.school.rooms)}")
        
        # Generate time slots if not already done
        if not self.school.time_slots:
            self.school.generate_time_slots()
        
        # Build assignment list: for each class, schedule all their subjects
        assignments = self._build_assignments()
        print(f"Total assignments to schedule: {len(assignments)}")
        
        # Try to generate timetable
        success = self._backtrack(assignments, 0)
        
        if success:
            print(f"✓ Successfully generated timetable with {len(self.timetable.entries)} entries!")
        else:
            print("✗ Could not find a valid timetable. Try relaxing some constraints or adding more resources.")
            # Try genetic algorithm as fallback
            print("Attempting genetic algorithm approach...")
            self._genetic_algorithm(assignments)
        
        return self.timetable
    
    def _build_assignments(self) -> List[Dict]:
        """Build list of all assignments that need to be scheduled"""
        assignments = []
        
        for class_obj in self.school.classes:
            for subject in class_obj.subjects:
                # Each subject needs to be scheduled for its hours_per_week
                for hour in range(subject.hours_per_week):
                    assignments.append({
                        'class': class_obj,
                        'subject': subject,
                        'hour_index': hour
                    })
        
        # Sort assignments by difficulty (subjects with more constraints first)
        assignments = self._order_assignments_by_difficulty(assignments)
        return assignments
    
    def _order_assignments_by_difficulty(self, assignments: List[Dict]) -> List[Dict]:
        """Order assignments by difficulty (most constrained first)"""
        def difficulty_score(assignment):
            subject = assignment['subject']
            class_obj = assignment['class']
            
            score = 0
            # Lab subjects are harder to schedule
            if subject.requires_lab:
                score += 10
            
            # Fewer qualified teachers makes it harder
            qualified_teachers = [t for t in self.school.teachers if t.can_teach(subject)]
            if qualified_teachers:
                score += 10 / len(qualified_teachers)
            
            # Larger classes need bigger rooms
            score += class_obj.num_students / 100
            
            return score
        
        return sorted(assignments, key=difficulty_score, reverse=True)
    
    def _backtrack(self, assignments: List[Dict], index: int, backtrack_count: int = 0) -> bool:
        """Backtracking algorithm with constraint satisfaction"""
        
        # Base case: all assignments scheduled
        if index >= len(assignments):
            return True
        
        # Check if we've backtracked too many times
        if backtrack_count > self.max_backtrack:
            return False
        
        assignment = assignments[index]
        class_obj = assignment['class']
        subject = assignment['subject']
        
        # Get possible values for this assignment
        possible_slots = self._get_possible_slots(class_obj, subject)
        
        # Try each possible slot
        for time_slot in possible_slots:
            # Find suitable teacher and room
            teacher = self._find_available_teacher(subject, time_slot)
            if not teacher:
                continue
            
            room = self._find_available_room(subject, class_obj, time_slot)
            if not room:
                continue
            
            # Create entry
            entry = TimeTableEntry(time_slot, class_obj, subject, teacher, room)
            
            # Check if entry satisfies hard constraints
            if not self.constraint_manager.check_hard_constraints(entry, self.timetable.entries):
                continue
            
            # Add entry to timetable
            self.timetable.add_entry(entry)
            
            # Recursively try to schedule remaining assignments
            if self._backtrack(assignments, index + 1, 0):
                return True
            
            # Backtrack: remove entry
            self.timetable.entries.remove(entry)
            if class_obj.id in self.timetable.schedule:
                if time_slot in self.timetable.schedule[class_obj.id]:
                    del self.timetable.schedule[class_obj.id][time_slot]
        
        return False
    
    def _get_possible_slots(self, class_obj: Class, subject: Subject) -> List[TimeSlot]:
        """Get possible time slots for a class-subject pair"""
        available_slots = []
        
        for time_slot in self.school.time_slots:
            # Check if class is free at this slot
            if not self.timetable.is_class_busy(class_obj, time_slot):
                available_slots.append(time_slot)
        
        # Shuffle to add randomness
        random.shuffle(available_slots)
        return available_slots
    
    def _find_available_teacher(self, subject: Subject, time_slot: TimeSlot) -> Optional[Teacher]:
        """Find an available teacher for the subject at given time slot"""
        qualified_teachers = [t for t in self.school.teachers if t.can_teach(subject)]
        
        # Prefer teachers who are not busy
        for teacher in qualified_teachers:
            if not self.timetable.is_teacher_busy(teacher, time_slot):
                if time_slot not in teacher.unavailable_slots:
                    return teacher
        
        return None
    
    def _find_available_room(self, subject: Subject, class_obj: Class, time_slot: TimeSlot) -> Optional[Room]:
        """Find an available room for the subject at given time slot"""
        suitable_rooms = []
        
        for room in self.school.rooms:
            # Check capacity
            if room.capacity < class_obj.num_students:
                continue
            
            # Check if lab is required
            if subject.requires_lab and not room.is_lab:
                continue
            
            # Check if room is free
            if not self.timetable.is_room_occupied(room, time_slot):
                suitable_rooms.append(room)
        
        # Return room with best fit (smallest suitable room)
        if suitable_rooms:
            suitable_rooms.sort(key=lambda r: r.capacity)
            return suitable_rooms[0]
        
        return None
    
    def _genetic_algorithm(self, assignments: List[Dict], population_size: int = 50, generations: int = 100):
        """Genetic algorithm approach as fallback"""
        print("Using genetic algorithm...")
        
        # Generate initial population
        population = []
        for _ in range(population_size):
            timetable = self._generate_random_timetable(assignments)
            population.append(timetable)
        
        best_timetable = None
        best_fitness = float('inf')
        
        for generation in range(generations):
            # Evaluate fitness
            fitness_scores = []
            for timetable in population:
                fitness = self._calculate_fitness(timetable)
                fitness_scores.append(fitness)
                
                if fitness < best_fitness:
                    best_fitness = fitness
                    best_timetable = copy.deepcopy(timetable)
            
            print(f"Generation {generation + 1}: Best fitness = {best_fitness}")
            
            # If we found a perfect solution, stop
            if best_fitness == 0:
                break
            
            # Selection and reproduction
            population = self._genetic_selection_and_reproduction(population, fitness_scores)
        
        if best_timetable:
            self.timetable = best_timetable
            print(f"Genetic algorithm completed. Best fitness: {best_fitness}")
    
    def _generate_random_timetable(self, assignments: List[Dict]) -> Timetable:
        """Generate a random timetable"""
        timetable = Timetable(self.school)
        
        for assignment in assignments:
            class_obj = assignment['class']
            subject = assignment['subject']
            
            # Randomly select time slot, teacher, and room
            time_slot = random.choice(self.school.time_slots)
            
            qualified_teachers = [t for t in self.school.teachers if t.can_teach(subject)]
            if not qualified_teachers:
                continue
            teacher = random.choice(qualified_teachers)
            
            suitable_rooms = [r for r in self.school.rooms 
                            if r.capacity >= class_obj.num_students 
                            and (not subject.requires_lab or r.is_lab)]
            if not suitable_rooms:
                continue
            room = random.choice(suitable_rooms)
            
            entry = TimeTableEntry(time_slot, class_obj, subject, teacher, room)
            timetable.add_entry(entry)
        
        return timetable
    
    def _calculate_fitness(self, timetable: Timetable) -> float:
        """Calculate fitness score (lower is better)"""
        score = 0.0
        
        for entry in timetable.entries:
            # Add penalty for hard constraint violations
            if not self.constraint_manager.check_hard_constraints(entry, 
                [e for e in timetable.entries if e != entry]):
                score += 1000
            
            # Add penalty for soft constraint violations
            score += self.constraint_manager.calculate_soft_constraint_score(entry,
                [e for e in timetable.entries if e != entry])
        
        return score
    
    def _genetic_selection_and_reproduction(self, population: List[Timetable], 
                                           fitness_scores: List[float]) -> List[Timetable]:
        """Select best timetables and create new generation"""
        new_population = []
        
        # Keep best 20%
        sorted_pop = sorted(zip(population, fitness_scores), key=lambda x: x[1])
        elite_count = len(population) // 5
        new_population.extend([t for t, _ in sorted_pop[:elite_count]])
        
        # Create new individuals through crossover and mutation
        while len(new_population) < len(population):
            # Select two parents (tournament selection)
            parent1 = self._tournament_selection(population, fitness_scores)
            parent2 = self._tournament_selection(population, fitness_scores)
            
            # Crossover
            child = self._crossover(parent1, parent2)
            
            # Mutation
            if random.random() < 0.1:  # 10% mutation rate
                child = self._mutate(child)
            
            new_population.append(child)
        
        return new_population
    
    def _tournament_selection(self, population: List[Timetable], 
                             fitness_scores: List[float], tournament_size: int = 5) -> Timetable:
        """Tournament selection"""
        tournament_indices = random.sample(range(len(population)), tournament_size)
        tournament_fitness = [fitness_scores[i] for i in tournament_indices]
        winner_index = tournament_indices[tournament_fitness.index(min(tournament_fitness))]
        return copy.deepcopy(population[winner_index])
    
    def _crossover(self, parent1: Timetable, parent2: Timetable) -> Timetable:
        """Crossover two timetables"""
        child = Timetable(self.school)
        
        # Take entries from both parents randomly
        for i in range(min(len(parent1.entries), len(parent2.entries))):
            if random.random() < 0.5:
                child.add_entry(copy.deepcopy(parent1.entries[i]))
            else:
                child.add_entry(copy.deepcopy(parent2.entries[i]))
        
        return child
    
    def _mutate(self, timetable: Timetable) -> Timetable:
        """Mutate a timetable by randomly changing some entries"""
        if not timetable.entries:
            return timetable
        
        # Randomly select an entry to mutate
        entry_to_mutate = random.choice(timetable.entries)
        
        # Change time slot
        new_time_slot = random.choice(self.school.time_slots)
        entry_to_mutate.time_slot = new_time_slot
        
        return timetable
    
    def optimize(self):
        """Optimize existing timetable to reduce soft constraint violations"""
        print("Optimizing timetable...")
        
        iterations = 0
        max_iterations = 1000
        
        while iterations < max_iterations:
            improved = False
            
            for i, entry in enumerate(self.timetable.entries):
                current_score = self.constraint_manager.calculate_soft_constraint_score(
                    entry, [e for j, e in enumerate(self.timetable.entries) if j != i])
                
                # Try different time slots
                for time_slot in self.school.time_slots:
                    # Create temporary entry with new time slot
                    temp_entry = TimeTableEntry(time_slot, entry.class_obj, entry.subject, 
                                               entry.teacher, entry.room)
                    
                    # Check hard constraints
                    if not self.constraint_manager.check_hard_constraints(
                        temp_entry, [e for j, e in enumerate(self.timetable.entries) if j != i]):
                        continue
                    
                    # Calculate new score
                    new_score = self.constraint_manager.calculate_soft_constraint_score(
                        temp_entry, [e for j, e in enumerate(self.timetable.entries) if j != i])
                    
                    # If better, update
                    if new_score < current_score:
                        entry.time_slot = time_slot
                        improved = True
                        break
                
                if improved:
                    break
            
            if not improved:
                break
            
            iterations += 1
        
        print(f"Optimization completed after {iterations} iterations")
