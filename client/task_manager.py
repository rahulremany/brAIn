import json
import os
from datetime import datetime, timedelta
from typing import List, Dict, Any


class TaskManager:
    def __init__(self, tasks_file: str = 'tasks.json'):
        self.tasks_file = tasks_file
        self.tasks = self.load_tasks()

    def load_tasks(self) -> List[Dict[str, Any]]:
        if os.path.exists(self.tasks_file):
            with open(self.tasks_file, 'r') as f:
                return json.load(f)
        return []

    def save_tasks(self):
        with open(self.tasks_file, 'w') as f:
            json.dump(self.tasks, f, indent=2)

    def create_task(self, title: str, description: str = '', due_date: str = None) -> Dict[str, Any]:
        task = {
            'id': len(self.tasks) + 1,
            'title': title,
            'description': description,
            'due_date': due_date,
            'created_at': datetime.now().isoformat(),
            'completed': False
        }
        self.tasks.append(task)
        self.save_tasks()
        return task

    def get_tasks(self) -> List[Dict[str, Any]]:
        return self.tasks

    def mark_completed(self, task_id: int):
        for task in self.tasks:
            if task['id'] == task_id:
                task['completed'] = True
                self.save_tasks()
                return True
        return False

    def get_due_tasks(self) -> List[Dict[str, Any]]:
        due_tasks = []
        for task in self.tasks:
            if task['due_date'] and not task['completed']:
                due_date = datetime.fromisoformat(task['due_date'])
                if due_date <= datetime.now():
                    due_tasks.append(task)
        return due_tasks
