# src/app_tracker/services/reminder_service.py
"""Collects upcoming master deadlines and job follow-ups."""
from dataclasses import dataclass
from datetime import date, timedelta
from app_tracker.data.repositories.master_repository import MasterRepository
from app_tracker.data.repositories.job_repository import JobRepository


@dataclass
class Reminder:
    kind: str          # 'Master Deadline' | 'Job Follow-up'
    title: str         # e.g. master name or "Company - Job title"
    due_date: str      # ISO date
    days_left: int


class ReminderService:
    def __init__(self, master_repo=None, job_repo=None):
        self.masters = master_repo or MasterRepository()
        self.jobs = job_repo or JobRepository()

    def upcoming(self, user_id: int, days_ahead: int = 7) -> list[Reminder]:
        today = date.today()
        until = today + timedelta(days=days_ahead)
        today_s, until_s = today.isoformat(), until.isoformat()

        reminders: list[Reminder] = []

        for m in self.masters.upcoming_deadlines(user_id, today_s, until_s):
            reminders.append(Reminder(
                kind="Master Deadline",
                title=m.master_name or "(unnamed master)",
                due_date=m.deadline,
                days_left=(date.fromisoformat(m.deadline) - today).days,
            ))

        for j in self.jobs.upcoming_followups(user_id, today_s, until_s):
            reminders.append(Reminder(
                kind="Job Follow-up",
                title=f"{j.company_name} - {j.job_title}",
                due_date=j.follow_up_date,
                days_left=(date.fromisoformat(j.follow_up_date) - today).days,
            ))

        # Soonest first
        reminders.sort(key=lambda r: r.days_left)
        return reminders
