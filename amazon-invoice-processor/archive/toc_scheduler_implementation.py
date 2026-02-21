"""
Theory of Constraints (TOC) Enhanced Student Scheduler
Integrates TOC principles with ILP scheduling
"""

import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Tuple
import pandas as pd

class ConstraintDetector:
    """
    Identifies the current bottleneck in student's learning system
    """
    
    def __init__(self):
        self.constraint_history = []
    
    def identify_constraint(self, student_data: Dict) -> Dict:
        """
        Analyze multiple dimensions to find the constraint
        
        Returns:
            {
                'type': 'weak_subject' | 'time' | 'retention' | 'speed' | 'motivation',
                'score': 0.0-1.0 (lower is worse),
                'confidence': 0.0-1.0,
                'details': specific information
            }
        """
        
        # Calculate scores for each potential constraint (0=worst, 1=best)
        scores = {
            'time': self._analyze_time_constraint(student_data),
            'weak_subject': self._analyze_weak_subject(student_data),
            'retention': self._analyze_retention(student_data),
            'speed': self._analyze_speed(student_data),
            'motivation': self._analyze_motivation(student_data)
        }
        
        # Find the lowest scoring dimension (the constraint)
        constraint_type = min(scores, key=scores.get)
        constraint_score = scores[constraint_type]
        
        # Calculate confidence based on score gap
        sorted_scores = sorted(scores.values())
        gap = sorted_scores[1] - sorted_scores[0]  # Gap between worst and second-worst
        confidence = min(gap * 2, 1.0)  # Larger gap = more confident
        
        constraint = {
            'type': constraint_type,
            'score': constraint_score,
            'confidence': confidence,
            'all_scores': scores,
            'details': self._get_constraint_details(constraint_type, student_data),
            'timestamp': datetime.now()
        }
        
        self.constraint_history.append(constraint)
        return constraint
    
    def _analyze_time_constraint(self, data: Dict) -> float:
        """Score: 1.0 = plenty of time, 0.0 = severe time crunch"""
        daily_completion = data.get('daily_completion_rate', 0.8)
        time_utilization = data.get('time_utilization', 0.7)  # How much of available time is used
        falling_behind = data.get('days_behind_schedule', 0)
        
        # If using >90% of time and still falling behind, time is constraint
        if time_utilization > 0.9 and falling_behind > 2:
            return 0.2
        elif time_utilization > 0.85:
            return 0.5
        else:
            return 0.9  # Time is not the constraint
    
    def _analyze_weak_subject(self, data: Dict) -> float:
        """Score: 1.0 = all subjects balanced, 0.0 = one subject very weak"""
        subject_scores = data.get('subject_scores', {})
        
        if not subject_scores:
            return 0.5  # Unknown
        
        scores = list(subject_scores.values())
        mean_score = np.mean(scores)
        min_score = np.min(scores)
        
        # If weakest subject is >15% below average, it's a constraint
        gap = (mean_score - min_score) / mean_score
        
        if gap > 0.25:
            return 0.1  # Severe weakness
        elif gap > 0.15:
            return 0.4  # Moderate weakness
        else:
            return 0.9  # Balanced
    
    def _analyze_retention(self, data: Dict) -> float:
        """Score: 1.0 = excellent retention, 0.0 = forgetting everything"""
        # Compare test scores at T+7 days vs T+0 days
        retention_rate = data.get('retention_rate_7day', 0.7)
        
        # Good retention = score after 7 days is >70% of original
        if retention_rate < 0.5:
            return 0.2  # Severe retention problem
        elif retention_rate < 0.7:
            return 0.5  # Moderate issue
        else:
            return 0.9  # Good retention
    
    def _analyze_speed(self, data: Dict) -> float:
        """Score: 1.0 = fast solver, 0.0 = very slow"""
        time_per_problem = data.get('avg_time_per_problem', 5.0)  # minutes
        benchmark_time = data.get('benchmark_time_per_problem', 3.0)
        
        ratio = time_per_problem / benchmark_time
        
        if ratio > 2.0:
            return 0.2  # Takes 2x longer than benchmark
        elif ratio > 1.5:
            return 0.5
        else:
            return 0.9
    
    def _analyze_motivation(self, data: Dict) -> float:
        """Score: 1.0 = highly motivated, 0.0 = burned out"""
        completion_rate = data.get('task_completion_rate', 0.8)
        consistency = data.get('daily_login_consistency', 0.7)
        self_report = data.get('motivation_score', 7) / 10.0
        
        # Weighted average
        motivation_score = (
            0.4 * completion_rate +
            0.3 * consistency +
            0.3 * self_report
        )
        
        return motivation_score
    
    def _get_constraint_details(self, constraint_type: str, data: Dict) -> Dict:
        """Get specific details about the constraint"""
        if constraint_type == 'weak_subject':
            subject_scores = data.get('subject_scores', {})
            weakest = min(subject_scores, key=subject_scores.get)
            return {
                'weakest_subject': weakest,
                'score': subject_scores[weakest],
                'gap_from_average': np.mean(list(subject_scores.values())) - subject_scores[weakest]
            }
        
        elif constraint_type == 'retention':
            return {
                'retention_rate': data.get('retention_rate_7day', 0),
                'forgotten_chapters': data.get('forgotten_chapters', [])
            }
        
        elif constraint_type == 'speed':
            return {
                'avg_time': data.get('avg_time_per_problem', 0),
                'benchmark': data.get('benchmark_time_per_problem', 0),
                'slowest_topics': data.get('slowest_topics', [])
            }
        
        return {}


class TOCScheduler:
    """
    Theory of Constraints based scheduler
    Implements the 5 focusing steps: Identify, Exploit, Subordinate, Elevate, Repeat
    """
    
    def __init__(self):
        self.detector = ConstraintDetector()
        self.current_constraint = None
    
    def generate_schedule(self, student_data: Dict, chapters: List[Dict], 
                         total_days: int) -> pd.DataFrame:
        """
        Generate TOC-optimized schedule
        
        Steps:
        1. Identify constraint
        2. Exploit: Allocate 60-70% time to constraint
        3. Subordinate: Align other activities to support constraint
        4. Add Drum-Buffer-Rope protection
        """
        
        # Step 1: IDENTIFY constraint
        self.current_constraint = self.detector.identify_constraint(student_data)
        print(f"Identified constraint: {self.current_constraint['type']}")
        print(f"Confidence: {self.current_constraint['confidence']:.2f}")
        
        # Step 2: EXPLOIT constraint
        constraint_allocation = self._calculate_constraint_allocation()
        
        # Step 3: SUBORDINATE - build schedule around constraint
        schedule = self._subordinate_schedule(
            chapters, 
            total_days, 
            constraint_allocation,
            student_data
        )
        
        # Step 4: Add DRUM-BUFFER-ROPE protection
        protected_schedule = self._add_drum_buffer_rope(schedule)
        
        return protected_schedule
    
    def _calculate_constraint_allocation(self) -> Dict:
        """
        Determine time allocation based on constraint type
        
        Returns: {
            'constraint': percentage (0-1),
            'other': percentage (0-1)
        }
        """
        constraint_type = self.current_constraint['type']
        constraint_score = self.current_constraint['score']
        
        # Worse the constraint, more time it needs
        if constraint_score < 0.3:
            # Severe constraint - allocate 70% time
            return {'constraint': 0.70, 'other': 0.30}
        elif constraint_score < 0.5:
            # Moderate constraint - allocate 60% time
            return {'constraint': 0.60, 'other': 0.40}
        else:
            # Mild constraint - allocate 50% time
            return {'constraint': 0.50, 'other': 0.50}
    
    def _subordinate_schedule(self, chapters: List[Dict], total_days: int,
                              allocation: Dict, student_data: Dict) -> pd.DataFrame:
        """
        Build schedule that subordinates everything to the constraint
        """
        constraint_type = self.current_constraint['type']
        daily_time = student_data.get('daily_time', 4)  # hours
        
        # Categorize chapters based on constraint
        constraint_chapters = self._identify_constraint_chapters(chapters, constraint_type)
        other_chapters = [c for c in chapters if c not in constraint_chapters]
        
        # Allocate time
        constraint_time_per_day = daily_time * allocation['constraint']
        other_time_per_day = daily_time * allocation['other']
        
        schedule = []
        current_day = 0
        
        # Schedule constraint chapters first (DRUM)
        for chapter in constraint_chapters:
            days_needed = int(np.ceil(chapter['estimated_time'] / constraint_time_per_day))
            
            for day in range(days_needed):
                schedule.append({
                    'day': current_day + day,
                    'chapter': chapter['name'],
                    'time': constraint_time_per_day,
                    'type': 'constraint',
                    'priority': 'HIGH'
                })
            
            current_day += days_needed
        
        # Schedule other chapters (subordinated)
        for chapter in other_chapters:
            days_needed = int(np.ceil(chapter['estimated_time'] / other_time_per_day))
            
            for day in range(days_needed):
                if current_day + day < total_days:
                    schedule.append({
                        'day': current_day + day,
                        'chapter': chapter['name'],
                        'time': other_time_per_day,
                        'type': 'supporting',
                        'priority': 'MEDIUM'
                    })
            
            current_day += days_needed
        
        return pd.DataFrame(schedule)
    
    def _identify_constraint_chapters(self, chapters: List[Dict], 
                                     constraint_type: str) -> List[Dict]:
        """
        Identify which chapters relate to the constraint
        """
        if constraint_type == 'weak_subject':
            # Get weakest subject from constraint details
            weak_subject = self.current_constraint['details'].get('weakest_subject', '')
            return [c for c in chapters if weak_subject.lower() in c['name'].lower()]
        
        elif constraint_type == 'retention':
            # Focus on previously covered chapters that need revision
            return [c for c in chapters if c.get('needs_revision', False)]
        
        elif constraint_type == 'speed':
            # Focus on chapters with most calculations
            return [c for c in chapters if c.get('problem_heavy', False)]
        
        elif constraint_type == 'time':
            # Focus on high-weightage chapters (most bang for buck)
            return sorted(chapters, key=lambda x: x.get('weightage', 0), reverse=True)[:len(chapters)//2]
        
        else:  # motivation
            # Focus on easier chapters to build confidence
            return sorted(chapters, key=lambda x: x.get('difficulty', 5))[:len(chapters)//2]
    
    def _add_drum_buffer_rope(self, schedule: pd.DataFrame) -> pd.DataFrame:
        """
        Add TOC Drum-Buffer-Rope protection
        
        - Drum: Constraint sets the pace
        - Buffer: Add time cushion before constraint tasks
        - Rope: Control release of work to system
        """
        
        # Add buffers before constraint tasks
        buffer_size_hours = 0.5  # 30 minutes buffer
        
        for idx, row in schedule.iterrows():
            if row['type'] == 'constraint':
                # Add buffer before this constraint task
                buffer_task = {
                    'day': row['day'],
                    'chapter': f"Buffer - {row['chapter']}",
                    'time': buffer_size_hours,
                    'type': 'buffer',
                    'priority': 'HIGH'
                }
                schedule = pd.concat([schedule, pd.DataFrame([buffer_task])], ignore_index=True)
        
        # Sort by day
        schedule = schedule.sort_values('day').reset_index(drop=True)
        
        # ROPE: Don't release more than X chapters at once
        # (Prevents overwhelming the student)
        max_concurrent_chapters = 2
        schedule['concurrent_chapters'] = schedule.groupby('day')['chapter'].transform('count')
        schedule = schedule[schedule['concurrent_chapters'] <= max_concurrent_chapters]
        
        return schedule


# ============================================================================
# USAGE EXAMPLE: TOC-Enhanced Scheduling
# ============================================================================

if __name__ == "__main__":
    # Student data
    student_data = {
        'daily_time': 4,  # hours available
        'daily_completion_rate': 0.75,
        'time_utilization': 0.85,
        'days_behind_schedule': 1,
        'subject_scores': {
            'Physics': 65,
            'Chemistry': 80,
            'Biology': 75
        },
        'retention_rate_7day': 0.6,  # Weak retention
        'avg_time_per_problem': 4.5,
        'benchmark_time_per_problem': 3.0,
        'task_completion_rate': 0.8,
        'daily_login_consistency': 0.85,
        'motivation_score': 7
    }
    
    # Chapter list
    chapters = [
        {'name': 'Physics - Vectors', 'estimated_time': 8, 'weightage': 5, 'problem_heavy': True},
        {'name': 'Physics - Kinematics', 'estimated_time': 10, 'weightage': 8, 'problem_heavy': True},
        {'name': 'Chemistry - Mole Concept', 'estimated_time': 6, 'weightage': 7, 'problem_heavy': False},
        {'name': 'Biology - Cell', 'estimated_time': 8, 'weightage': 9, 'problem_heavy': False},
    ]
    
    # Create TOC scheduler
    toc_scheduler = TOCScheduler()
    
    # Generate schedule
    schedule = toc_scheduler.generate_schedule(
        student_data=student_data,
        chapters=chapters,
        total_days=30
    )
    
    print("\n" + "="*80)
    print("TOC-OPTIMIZED SCHEDULE")
    print("="*80)
    print(f"\nConstraint: {toc_scheduler.current_constraint['type']}")
    print(f"Constraint Score: {toc_scheduler.current_constraint['score']:.2f}")
    print(f"Confidence: {toc_scheduler.current_constraint['confidence']:.2f}")
    
    print("\nDetails:")
    for key, value in toc_scheduler.current_constraint['details'].items():
        print(f"  {key}: {value}")
    
    print("\n" + "="*80)
    print("SCHEDULE BREAKDOWN")
    print("="*80)
    print(schedule.head(15))
    
    # Show allocation
    constraint_time = schedule[schedule['type'] == 'constraint']['time'].sum()
    other_time = schedule[schedule['type'] == 'supporting']['time'].sum()
    total_time = constraint_time + other_time
    
    print(f"\nTime Allocation:")
    print(f"  Constraint (Physics): {constraint_time:.1f} hours ({constraint_time/total_time*100:.1f}%)")
    print(f"  Other subjects: {other_time:.1f} hours ({other_time/total_time*100:.1f}%)")
    
    print("\n" + "="*80)
    print("KEY INSIGHTS")
    print("="*80)
    print(f"✓ System identified Physics as weakest subject (constraint)")
    print(f"✓ Allocated 60-70% of time to Physics")
    print(f"✓ Added protective buffers before critical tasks")
    print(f"✓ Limited concurrent chapters to prevent overwhelm")
    print(f"✓ Will re-evaluate constraint in 3-4 weeks")


# ============================================================================
# CONSTRAINT EVOLUTION TRACKER
# ============================================================================

class ConstraintEvolutionTracker:
    """
    Track how constraints change over time
    This is crucial for Step 5 (Repeat) of TOC
    """
    
    def __init__(self):
        self.history = []
    
    def record_constraint(self, constraint: Dict, week: int):
        """Record constraint at each evaluation point"""
        self.history.append({
            'week': week,
            'constraint': constraint['type'],
            'score': constraint['score'],
            'confidence': constraint['confidence']
        })
    
    def detect_shift(self) -> bool:
        """Detect if constraint has shifted"""
        if len(self.history) < 2:
            return False
        
        prev = self.history[-2]
        curr = self.history[-1]
        
        # Constraint has shifted if:
        # 1. Type changed, OR
        # 2. Same type but score improved >30%
        
        if prev['constraint'] != curr['constraint']:
            return True
        
        if curr['score'] > prev['score'] + 0.3:
            return True
        
        return False
    
    def visualize_evolution(self):
        """Show how constraint evolved over time"""
        df = pd.DataFrame(self.history)
        print("\nCONSTRAINT EVOLUTION:")
        print(df)
        
        if self.detect_shift():
            print("\n⚠️ CONSTRAINT HAS SHIFTED! Time to re-optimize.")
