import tkinter as tk
from tkinter import ttk, scrolledtext
import threading
import json
from datetime import datetime
from client.task_manager import TaskManager
from client.focus_manager import FocusManager
from client.indexer import tag_and_summarize


class ChatbotApp:
    def __init__(self, root):
        self.root = root
        self.root.title("brAIn Chatbot")
        self.root.geometry("600x500")
        
        # Initialize managers
        self.task_manager = TaskManager()
        self.focus_manager = FocusManager()
        
        # Create UI
        self.create_widgets()
        
        # Start focus session
        self.focus_manager.start_focus_session("brAIn Chatbot")

    def create_widgets(self):
        # Chat display
        self.chat_display = scrolledtext.ScrolledText(
            self.root, 
            wrap=tk.WORD, 
            state=tk.DISABLED,
            height=20
        )
        self.chat_display.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Input frame
        input_frame = ttk.Frame(self.root)
        input_frame.pack(fill=tk.X, padx=10, pady=5)
        
        # Message input
        self.message_input = ttk.Entry(input_frame, font=('Arial', 12))
        self.message_input.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.message_input.bind('<Return>', self.send_message)
        
        # Send button
        send_button = ttk.Button(input_frame, text="Send", command=self.send_message)
        send_button.pack(side=tk.RIGHT, padx=(5, 0))
        
        # Add welcome message
        self.add_message("brAIn", "Hello! I'm brAIn, your AI assistant. How can I help you today?")

    def add_message(self, sender, message):
        self.chat_display.config(state=tk.NORMAL)
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.chat_display.insert(tk.END, f"[{timestamp}] {sender}: {message}\n\n")
        self.chat_display.config(state=tk.DISABLED)
        self.chat_display.see(tk.END)

    def send_message(self, event=None):
        message = self.message_input.get().strip()
        if not message:
            return
        
        self.add_message("You", message)
        self.message_input.delete(0, tk.END)
        
        # Process message in a separate thread
        threading.Thread(target=self.process_message, args=(message,), daemon=True).start()

    def process_message(self, message):
        response = self.generate_response(message)
        self.root.after(0, lambda: self.add_message("brAIn", response))

    def generate_response(self, message):
        message_lower = message.lower()
        
        # Focus management commands
        if "focus stats" in message_lower or "show focus" in message_lower:
            # End current session and start a new one to get accurate stats
            self.focus_manager.end_focus_session()
            self.focus_manager.start_focus_session("brAIn Chatbot")
            stats = self.focus_manager.get_focus_stats()
            return f"Focus Statistics:\nTotal sessions: {stats['total_sessions']}\nTotal time: {stats['total_time']:.2f} seconds"
        
        # Task management commands
        elif "create task" in message_lower or "add task" in message_lower:
            # Simple task creation - in a real app, you'd have a more sophisticated parser
            task_title = message.replace("create task", "").replace("add task", "").strip()
            if task_title:
                task = self.task_manager.create_task(task_title)
                return f"Created task: {task['title']} (ID: {task['id']})"
            else:
                return "Please provide a task title."
        
        elif "list tasks" in message_lower or "show tasks" in message_lower:
            tasks = self.task_manager.get_tasks()
            if not tasks:
                return "No tasks found."
            task_list = "\n".join([f"- {task['title']} (ID: {task['id']})" for task in tasks])
            return f"Your tasks:\n{task_list}"
        
        elif "complete task" in message_lower:
            # Extract task ID - simple implementation
            try:
                task_id = int(message.split()[-1])
                if self.task_manager.mark_completed(task_id):
                    return f"Task {task_id} marked as completed!"
                else:
                    return f"Task {task_id} not found."
            except ValueError:
                return "Please provide a valid task ID."
        
        elif "focus suggestions" in message_lower:
            suggestions = self.focus_manager.suggest_focus_improvements()
            if suggestions:
                return "Focus suggestions:\n" + "\n".join([f"- {s}" for s in suggestions])
            else:
                return "No specific suggestions at this time."
        
        # NLP processing
        elif "analyze" in message_lower or "tag" in message_lower:
            text_to_analyze = message.replace("analyze", "").replace("tag", "").strip()
            if text_to_analyze:
                tags, summary = tag_and_summarize(text_to_analyze)
                return f"Analysis:\nTags: {tags}\nSummary: {summary}"
            else:
                return "Please provide text to analyze."
        
        # Default response
        else:
            return f"I received your message: '{message}'. I can help with tasks, focus management, and text analysis. Try commands like 'create task', 'list tasks', 'focus stats', or 'analyze text'."


def main():
    root = tk.Tk()
    app = ChatbotApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
