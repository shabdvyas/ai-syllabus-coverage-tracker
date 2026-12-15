"""AI Syllabus Coverage Tracker - pure stdlib demo."""
from dataclasses import dataclass, field
from datetime import date, timedelta

@dataclass
class Chapter:
    name: str
    topics: int
    done: int
    weight: float = 1.0
    last_revised_days_ago: int = 0
    @property
    def fraction(self):
        return self.done / self.topics if self.topics else 1.0
    @property
    def remaining(self):
        return self.topics - self.done

@dataclass
class Subject:
    name: str
    chapters: list = field(default_factory=list)
    def coverage(self):
        total = sum(c.topics * c.weight for c in self.chapters)
        done = sum(c.done * c.weight for c in self.chapters)
        return round(done / total * 100, 1) if total else 100.0
    def remaining_topics(self):
        return sum(c.remaining for c in self.chapters)

class SyllabusTracker:
    def __init__(self):
        self.subjects = []
    def add_subject(self, subject):
        self.subjects.append(subject)
    def overall(self):
        total = sum(c.topics * c.weight for s in self.subjects for c in s.chapters)
        done = sum(c.done * c.weight for s in self.subjects for c in s.chapters)
        return round(done / total * 100, 1) if total else 100.0
    def priorities(self):
        items = []
        for s in self.subjects:
            for c in s.chapters:
                if c.remaining:
                    urgency = c.remaining * c.weight * (1 + c.last_revised_days_ago / 30)
                    items.append((round(urgency, 2), s.name, c))
        return sorted(items, key=lambda x: -x[0])
    def revision_due(self, threshold=14):
        return [(s.name, c.name, c.last_revised_days_ago)
                for s in self.subjects for c in s.chapters
                if c.fraction > 0.5 and c.last_revised_days_ago >= threshold]
    def daily_plan(self, days, topics_per_day=None):
        remaining = sum(s.remaining_topics() for s in self.subjects)
        per_day = topics_per_day or max(1, -(-remaining // max(days, 1)))
        queue = [(name, c.name, c.remaining) for _, name, c in self.priorities()]
        plan = []
        day = date.today()
        while queue and len(plan) < days:
            budget, tasks = per_day, []
            while budget > 0 and queue:
                subj, chap, left = queue[0]
                take = min(budget, left)
                tasks.append(f"{subj}: {chap} ({take} topics)")
                budget -= take
                if take == left: queue.pop(0)
                else: queue[0] = (subj, chap, left - take)
            plan.append((day.isoformat(), tasks))
            day += timedelta(days=1)
        return plan, per_day
    def report(self, days=14):
        lines = ["=== AI Syllabus Coverage Tracker ==="]
        for s in self.subjects:
            bar = "#" * int(s.coverage() // 5) + "-" * (20 - int(s.coverage() // 5))
            lines.append(f"{s.name:<14} [{bar}] {s.coverage()}%  left={s.remaining_topics()}")
        lines.append(f"Overall weighted coverage: {self.overall()}%")
        lines.append("Top priorities:")
        for urgency, subj, c in self.priorities()[:4]:
            lines.append(f"  {subj} > {c.name}: {c.remaining} topics (urgency {urgency})")
        lines.append(f"Revision due: {self.revision_due() or 'none'}")
        plan, per_day = self.daily_plan(days)
        lines.append(f"Plan: {per_day} topics/day to finish in {days} days")
        for d, tasks in plan[:5]:
            lines.append(f"  {d}: " + "; ".join(tasks))
        return "\n".join(lines)

def main():
    t = SyllabusTracker()
    t.add_subject(Subject("Mathematics", [Chapter("Algebra",12,10,1.5,20),
        Chapter("Geometry",10,6,1.2,5), Chapter("Trigonometry",8,2,1.3,30)]))
    t.add_subject(Subject("Science", [Chapter("Physics - Motion",9,9,1.4,18),
        Chapter("Chemistry - Acids",8,5,1.0,3), Chapter("Biology - Cells",7,7,0.9,16)]))
    t.add_subject(Subject("English", [Chapter("Grammar",10,8,1.0,2),
        Chapter("Literature",8,4,1.1,9)]))
    print(t.report(days=14))

if __name__ == "__main__":
    main()
