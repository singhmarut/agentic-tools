"""
AI-Powered Student Time Planning - Implementation Examples
Complete working code examples for each algorithm layer
"""

# ============================================================================
# LAYER 1: BASE SCHEDULE GENERATION USING INTEGER LINEAR PROGRAMMING
# ============================================================================

from pulp import *
from datetime import datetime, timedelta
import pandas as pd

def generate_base_schedule(chapters, student_profile, constraints):
    """
    Generate initial schedule using Integer Linear Programming
    
    Args:
        chapters: List of dict with {name, estimated_time, weightage, prerequisites}
        student_profile: Dict with {daily_time, exam_date, start_date}
        constraints: Dict with {max_daily_hours, min_revision_gap}
    
    Returns:
        DataFrame with schedule
    """
    
    # Calculate total days available
    days = (student_profile['exam_date'] - student_profile['start_date']).days
    day_list = list(range(days))
    
    # Create the problem
    prob = LpProblem("Student_Schedule", LpMaximize)
    
    # Decision variables: x[chapter, day] = 1 if chapter scheduled on day
    x = LpVariable.dicts("schedule",
                         ((c['name'], d) for c in chapters for d in day_list),
                         cat='Binary')
    
    # Helper variable: y[chapter] = 1 if chapter is completed
    y = LpVariable.dicts("completed",
                         (c['name'] for c in chapters),
                         cat='Binary')
    
    # Objective: Maximize weighted completion
    prob += lpSum([c['weightage'] * y[c['name']] for c in chapters])
    
    # Constraint 1: Each chapter assigned to exactly one day (if completed)
    for c in chapters:
        prob += lpSum([x[c['name'], d] for d in day_list]) == y[c['name']]
    
    # Constraint 2: Daily time limit
    for d in day_list:
        prob += lpSum([c['estimated_time'] * x[c['name'], d] 
                      for c in chapters]) <= student_profile['daily_time']
    
    # Constraint 3: Prerequisites must be satisfied
    for c in chapters:
        if c['prerequisites']:
            for prereq in c['prerequisites']:
                for d in day_list:
                    # If c is scheduled on day d, prerequisite must be before d
                    prob += lpSum([x[prereq, d2] for d2 in day_list if d2 < d]) >= x[c['name'], d]
    
    # Constraint 4: Leave time before exam for revision
    revision_days = 7
    for c in chapters:
        prob += lpSum([x[c['name'], d] for d in day_list[-revision_days:]]) == 0
    
    # Solve
    prob.solve(PULP_CBC_CMD(msg=0))
    
    # Extract schedule
    schedule = []
    for c in chapters:
        for d in day_list:
            if value(x[c['name'], d]) == 1:
                schedule.append({
                    'chapter': c['name'],
                    'day': d,
                    'date': student_profile['start_date'] + timedelta(days=d),
                    'time': c['estimated_time']
                })
    
    return pd.DataFrame(schedule)


# Example usage
if __name__ == "__main__":
    chapters = [
        {'name': 'Vectors', 'estimated_time': 8, 'weightage': 5, 'prerequisites': []},
        {'name': 'Kinematics', 'estimated_time': 10, 'weightage': 8, 'prerequisites': ['Vectors']},
        {'name': 'Laws of Motion', 'estimated_time': 12, 'weightage': 10, 'prerequisites': ['Kinematics']},
    ]
    
    student_profile = {
        'daily_time': 4,  # hours
        'exam_date': datetime(2026, 1, 15),
        'start_date': datetime(2025, 3, 1)
    }
    
    constraints = {
        'max_daily_hours': 5,
        'min_revision_gap': 7
    }
    
    schedule = generate_base_schedule(chapters, student_profile, constraints)
    print(schedule)


# ============================================================================
# LAYER 2: SPACED REPETITION USING SM-2 ALGORITHM
# ============================================================================

class SpacedRepetitionScheduler:
    """
    Implements SuperMemo SM-2 algorithm for optimal revision timing
    """
    
    def __init__(self):
        self.cards = {}  # {chapter_name: {interval, ef, next_review}}
    
    def add_chapter(self, chapter_name):
        """Initialize a new chapter for tracking"""
        self.cards[chapter_name] = {
            'interval': 1,  # days until next review
            'easiness_factor': 2.5,  # how easy the material is
            'next_review': datetime.now(),
            'review_count': 0
        }
    
    def update_after_test(self, chapter_name, quality):
        """
        Update scheduling after student performance
        
        Args:
            chapter_name: Name of chapter
            quality: Performance score 0-5 (0=complete fail, 5=perfect)
        """
        card = self.cards[chapter_name]
        
        if quality >= 3:
            # Correct answer - increase interval
            if card['review_count'] == 0:
                card['interval'] = 1
            elif card['review_count'] == 1:
                card['interval'] = 6
            else:
                card['interval'] = round(card['interval'] * card['easiness_factor'])
            
            card['review_count'] += 1
        else:
            # Incorrect - reset to beginning
            card['interval'] = 1
            card['review_count'] = 0
        
        # Update easiness factor
        ef = card['easiness_factor']
        ef = ef + (0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02))
        card['easiness_factor'] = max(1.3, ef)  # Minimum EF of 1.3
        
        # Set next review date
        card['next_review'] = datetime.now() + timedelta(days=card['interval'])
    
    def get_due_reviews(self, exam_date=None):
        """
        Get list of chapters due for review
        
        Args:
            exam_date: If provided, increase frequency as exam approaches
        """
        due = []
        current_time = datetime.now()
        
        for chapter, card in self.cards.items():
            if current_time >= card['next_review']:
                # If exam is close, review more frequently
                if exam_date:
                    days_to_exam = (exam_date - current_time).days
                    if days_to_exam <= 30:
                        # Force review if not seen in last 3 days
                        if (current_time - card['next_review']).days > 3:
                            due.append(chapter)
                    else:
                        due.append(chapter)
                else:
                    due.append(chapter)
        
        return due


# Example usage
scheduler = SpacedRepetitionScheduler()
scheduler.add_chapter('Vectors')
scheduler.add_chapter('Kinematics')

# After student takes test
scheduler.update_after_test('Vectors', quality=4)  # Good performance
scheduler.update_after_test('Kinematics', quality=2)  # Poor performance

# Check what needs review
due_chapters = scheduler.get_due_reviews(exam_date=datetime(2026, 1, 15))
print("Due for review:", due_chapters)


# ============================================================================
# LAYER 3: ADAPTIVE LEARNING USING BAYESIAN OPTIMIZATION
# ============================================================================

import numpy as np
from scipy.stats import norm
from scipy.optimize import minimize

class BayesianPersonalizer:
    """
    Learn student-specific parameters using Bayesian optimization
    """
    
    def __init__(self):
        self.observations = []  # List of (params, outcome) tuples
        self.param_bounds = {
            'study_duration': (30, 120),  # minutes per session
            'practice_ratio': (0.3, 0.7),  # practice vs theory
            'break_frequency': (30, 60)   # minutes between breaks
        }
    
    def expected_improvement(self, params, observations):
        """
        Calculate expected improvement for given parameters
        Uses Gaussian Process surrogate model
        """
        if not observations:
            return 1.0  # Maximum uncertainty
        
        # Extract X (parameters) and y (outcomes)
        X = np.array([obs[0] for obs in observations])
        y = np.array([obs[1] for obs in observations])
        
        # Simple GP: assume outcomes follow normal distribution
        mu = np.mean(y)
        sigma = np.std(y) if len(y) > 1 else 1.0
        
        # Calculate improvement
        y_max = np.max(y)
        z = (params - mu) / (sigma + 1e-9)
        ei = (params - y_max) * norm.cdf(z) + sigma * norm.pdf(z)
        
        return ei
    
    def suggest_next_config(self):
        """
        Suggest next parameter configuration to try
        """
        def neg_ei(x):
            params_dict = {
                'study_duration': x[0],
                'practice_ratio': x[1],
                'break_frequency': x[2]
            }
            return -self.expected_improvement(x, self.observations)
        
        # Random initial guess
        x0 = [
            np.random.uniform(*self.param_bounds['study_duration']),
            np.random.uniform(*self.param_bounds['practice_ratio']),
            np.random.uniform(*self.param_bounds['break_frequency'])
        ]
        
        # Optimize
        bounds = [self.param_bounds[k] for k in ['study_duration', 'practice_ratio', 'break_frequency']]
        result = minimize(neg_ei, x0, bounds=bounds, method='L-BFGS-B')
        
        return {
            'study_duration': result.x[0],
            'practice_ratio': result.x[1],
            'break_frequency': result.x[2]
        }
    
    def record_outcome(self, params, test_score, completion_rate):
        """
        Record outcome for given parameter configuration
        
        Args:
            params: Dict of parameters used
            test_score: Student's test score (0-100)
            completion_rate: How much of schedule was completed (0-1)
        """
        # Combined outcome metric
        outcome = 0.7 * test_score + 0.3 * (completion_rate * 100)
        
        params_array = np.array([
            params['study_duration'],
            params['practice_ratio'],
            params['break_frequency']
        ])
        
        self.observations.append((params_array, outcome))


# Example usage
personalizer = BayesianPersonalizer()

# Simulate learning over time
for iteration in range(10):
    # Get suggested parameters
    params = personalizer.suggest_next_config()
    print(f"Iteration {iteration + 1}: Try {params}")
    
    # Simulate student using these parameters (in real app, this would be actual data)
    test_score = 70 + np.random.randn() * 10
    completion_rate = 0.8 + np.random.randn() * 0.1
    
    # Record outcome
    personalizer.record_outcome(params, test_score, completion_rate)
    
    print(f"  Result: Score={test_score:.1f}, Completion={completion_rate:.2f}")


# ============================================================================
# LAYER 4: REAL-TIME RESCHEDULING
# ============================================================================

class RealTimeRescheduler:
    """
    Handle disruptions and replan schedule on the fly
    """
    
    def __init__(self, base_schedule):
        self.schedule = base_schedule.copy()
        self.completed_tasks = set()
    
    def mark_complete(self, task_id):
        """Mark a task as completed"""
        self.completed_tasks.add(task_id)
    
    def detect_falling_behind(self, current_date):
        """
        Check if student is falling behind schedule
        Returns: (is_behind, days_behind, critical_tasks)
        """
        expected_complete = self.schedule[self.schedule['date'] <= current_date]
        expected_ids = set(expected_complete['chapter'].values)
        
        missing = expected_ids - self.completed_tasks
        
        if not missing:
            return False, 0, []
        
        # Calculate how many days behind
        latest_missed = expected_complete[expected_complete['chapter'].isin(missing)]['date'].max()
        days_behind = (current_date - latest_missed).days
        
        # Identify critical tasks (high weightage, near exam)
        critical = expected_complete[
            (expected_complete['chapter'].isin(missing)) &
            (expected_complete['weightage'] > 7)
        ]
        
        return True, days_behind, list(critical['chapter'])
    
    def replan(self, current_date, remaining_time_per_day, exam_date):
        """
        Generate new schedule from current date to exam
        
        Args:
            current_date: Today's date
            remaining_time_per_day: Hours available per day
            exam_date: Final exam date
        """
        # Get incomplete tasks
        incomplete = self.schedule[~self.schedule['chapter'].isin(self.completed_tasks)]
        
        # Sort by priority: weightage + urgency
        days_to_exam = (exam_date - current_date).days
        incomplete['urgency'] = incomplete['weightage'] / days_to_exam
        incomplete = incomplete.sort_values('urgency', ascending=False)
        
        # Greedy allocation
        new_schedule = []
        current_day = current_date
        daily_time_used = 0
        
        for _, task in incomplete.iterrows():
            if daily_time_used + task['time'] > remaining_time_per_day:
                # Move to next day
                current_day += timedelta(days=1)
                daily_time_used = 0
                
                # Check if we've run out of time
                if current_day >= exam_date:
                    print(f"WARNING: Cannot fit task '{task['chapter']}' before exam!")
                    continue
            
            new_schedule.append({
                'chapter': task['chapter'],
                'date': current_day,
                'time': task['time'],
                'weightage': task['weightage']
            })
            
            daily_time_used += task['time']
        
        return pd.DataFrame(new_schedule)


# Example usage
base_schedule = pd.DataFrame({
    'chapter': ['Ch1', 'Ch2', 'Ch3', 'Ch4'],
    'date': [datetime(2025, 3, 1), datetime(2025, 3, 2), 
             datetime(2025, 3, 3), datetime(2025, 3, 4)],
    'time': [4, 5, 3, 4],
    'weightage': [8, 9, 6, 7]
})

rescheduler = RealTimeRescheduler(base_schedule)
rescheduler.mark_complete('Ch1')
# Ch2 was missed!

is_behind, days, critical = rescheduler.detect_falling_behind(datetime(2025, 3, 3))
if is_behind:
    print(f"Student is {days} days behind!")
    print(f"Critical tasks: {critical}")
    
    # Replan
    new_schedule = rescheduler.replan(
        current_date=datetime(2025, 3, 3),
        remaining_time_per_day=5,
        exam_date=datetime(2025, 3, 10)
    )
    print("\nNew schedule:")
    print(new_schedule)


# ============================================================================
# PUTTING IT ALL TOGETHER: MAIN SCHEDULER CLASS
# ============================================================================

class AIStudentPlanner:
    """
    Complete AI-powered student planning system
    Orchestrates all algorithm layers
    """
    
    def __init__(self):
        self.base_scheduler = None
        self.spaced_rep = SpacedRepetitionScheduler()
        self.personalizer = BayesianPersonalizer()
        self.rescheduler = None
    
    def initialize(self, chapters, student_profile):
        """Create initial schedule"""
        print("Generating base schedule...")
        self.base_scheduler = generate_base_schedule(chapters, student_profile, {})
        self.rescheduler = RealTimeRescheduler(self.base_scheduler)
        
        # Add all chapters to spaced repetition system
        for chapter in chapters:
            self.spaced_rep.add_chapter(chapter['name'])
        
        return self.base_scheduler
    
    def daily_update(self, completed_tasks, test_scores, current_date):
        """
        Called each day to update schedule
        
        Args:
            completed_tasks: List of task IDs completed today
            test_scores: Dict of {chapter: score} for any tests taken
            current_date: Today's date
        """
        # 1. Mark tasks complete
        for task in completed_tasks:
            self.rescheduler.mark_complete(task)
        
        # 2. Update spaced repetition based on test scores
        for chapter, score in test_scores.items():
            quality = int(score / 20)  # Convert 0-100 to 0-5 scale
            self.spaced_rep.update_after_test(chapter, quality)
        
        # 3. Check if replanning needed
        is_behind, days, critical = self.rescheduler.detect_falling_behind(current_date)
        
        if is_behind:
            print(f"Replanning needed! {days} days behind on: {critical}")
            # Trigger replanning
            new_schedule = self.rescheduler.replan(
                current_date=current_date,
                remaining_time_per_day=5,
                exam_date=datetime(2026, 1, 15)
            )
            return new_schedule
        
        # 4. Add revision tasks for due chapters
        due_reviews = self.spaced_rep.get_due_reviews(exam_date=datetime(2026, 1, 15))
        
        return {
            'schedule_ok': True,
            'due_reviews': due_reviews
        }


# Example: Full system usage
if __name__ == "__main__":
    planner = AIStudentPlanner()
    
    chapters = [
        {'name': 'Vectors', 'estimated_time': 8, 'weightage': 5, 'prerequisites': []},
        {'name': 'Kinematics', 'estimated_time': 10, 'weightage': 8, 'prerequisites': ['Vectors']},
    ]
    
    student_profile = {
        'daily_time': 4,
        'exam_date': datetime(2026, 1, 15),
        'start_date': datetime(2025, 3, 1)
    }
    
    # Initialize
    schedule = planner.initialize(chapters, student_profile)
    print("Initial schedule created!")
    
    # Simulate daily progress
    planner.daily_update(
        completed_tasks=['Vectors'],
        test_scores={'Vectors': 85},
        current_date=datetime(2025, 3, 1)
    )
    
    print("\nSystem updated successfully!")
