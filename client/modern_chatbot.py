import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import threading
import json
from datetime import datetime
from client.task_manager import TaskManager
from client.focus_manager import FocusManager
from client.indexer import tag_and_summarize


class ModernChatbotApp:
    def __init__(self, root):
        self.root = root
        
        # Initialize theme (dark mode by default)
        self.is_dark_mode = True
        self.setup_theme()
        
        self.setup_window()
        
        # Initialize managers
        self.task_manager = TaskManager()
        self.focus_manager = FocusManager()
        
        # Create modern UI
        self.create_modern_ui()
        
        # Start focus session
        self.focus_manager.start_focus_session("brAIn Chatbot")

    def setup_theme(self):
        """Initialize theme colors"""
        if self.is_dark_mode:
            self.colors = {
                'bg_primary': '#1a1a1a',
                'bg_secondary': '#2a2a2a',
                'text_primary': '#ffffff',
                'text_secondary': '#888888',
                'text_placeholder': '#666666',
                'accent': '#007AFF',
                'success': '#00ff88',
                'input_bg': '#2a2a2a',
                'button_bg': '#2a2a2a',
                'send_bg': '#007AFF'
            }
            self.logo_emoji = "🧠"
            self.theme_icon = "🌙"
        else:
            self.colors = {
                'bg_primary': '#ffffff',
                'bg_secondary': '#f5f5f5',
                'text_primary': '#000000',
                'text_secondary': '#666666',
                'text_placeholder': '#999999',
                'accent': '#007AFF',
                'success': '#00aa55',
                'input_bg': '#f5f5f5',
                'button_bg': '#f5f5f5',
                'send_bg': '#007AFF'
            }
            self.logo_emoji = "🧠"  # Same emoji for both themes
            self.theme_icon = "☀️"

    def setup_window(self):
        self.root.title("brAIn - AI Memory Layer")
        self.root.geometry("900x700")
        self.root.configure(bg=self.colors['bg_primary'])
        
        # Center the window
        self.root.update_idletasks()
        x = (self.root.winfo_screenwidth() // 2) - (900 // 2)
        y = (self.root.winfo_screenheight() // 2) - (700 // 2)
        self.root.geometry(f"900x700+{x}+{y}")

    def toggle_theme(self):
        """Toggle between light and dark mode"""
        self.is_dark_mode = not self.is_dark_mode
        self.setup_theme()
        self.apply_theme()

    def apply_theme(self):
        """Apply current theme to all UI elements"""
        # Update root window
        self.root.configure(bg=self.colors['bg_primary'])
        
        # Update logo
        self.logo_label.config(
            text=self.logo_emoji,
            fg=self.colors['accent'],
            bg=self.colors['bg_primary']
        )
        
        # Update theme button
        self.theme_button.config(
            text=self.theme_icon,
            bg=self.colors['button_bg'],
            fg=self.colors['text_primary']
        )
        
        # Update status
        self.status_label.config(
            fg=self.colors['success'],
            bg=self.colors['bg_primary']
        )
        
        # Update chat display
        self.chat_display.config(
            bg=self.colors['bg_secondary'],
            fg=self.colors['text_primary'],
            selectbackground='#404040' if self.is_dark_mode else '#e0e0e0'
        )
        
        # Update input area
        self.message_input.config(
            bg=self.colors['input_bg'],
            fg=self.colors['text_primary'],
            insertbackground=self.colors['text_primary']
        )
        
        # Update send button
        self.send_button.config(
            bg=self.colors['send_bg'],
            fg='#ffffff'
        )
        
        # Update all frames and labels
        self.update_widget_colors(self.root)

    def update_widget_colors(self, widget):
        """Recursively update widget colors"""
        try:
            if isinstance(widget, tk.Frame):
                widget.configure(bg=self.colors['bg_primary'])
            elif isinstance(widget, tk.Label):
                if widget.cget('text') == 'brAIn':
                    widget.configure(fg=self.colors['text_primary'], bg=self.colors['bg_primary'])
                elif 'AI Memory Layer' in widget.cget('text'):
                    widget.configure(fg=self.colors['accent'], bg=self.colors['bg_primary'])
                else:
                    widget.configure(fg=self.colors['text_secondary'], bg=self.colors['bg_primary'])
            elif isinstance(widget, tk.Button) and widget != self.send_button and widget != self.theme_button:
                widget.configure(bg=self.colors['button_bg'], fg=self.colors['text_primary'])
        except:
            pass
        
        # Recursively update children
        for child in widget.winfo_children():
            self.update_widget_colors(child)

    def create_modern_ui(self):
        # Main container with padding
        main_frame = tk.Frame(self.root, bg=self.colors['bg_primary'])
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Header
        self.create_header(main_frame)
        
        # Chat area
        self.create_chat_area(main_frame)
        
        # Input area
        self.create_input_area(main_frame)
        
        # Sidebar for quick actions
        self.create_sidebar(main_frame)

    def create_header(self, parent):
        header_frame = tk.Frame(parent, bg=self.colors['bg_primary'], height=60)
        header_frame.pack(fill=tk.X, pady=(0, 20))
        header_frame.pack_propagate(False)
        
        # Logo container
        logo_frame = tk.Frame(header_frame, bg=self.colors['bg_primary'])
        logo_frame.pack(side=tk.LEFT, pady=15)
        
        # Custom brain logo
        self.logo_label = tk.Label(
            logo_frame, 
            text=self.logo_emoji, 
            font=('SF Pro Display', 32),
            fg=self.colors['accent'],
            bg=self.colors['bg_primary']
        )
        self.logo_label.pack(side=tk.LEFT)
        
        # Brand name with custom styling
        brand_frame = tk.Frame(logo_frame, bg=self.colors['bg_primary'])
        brand_frame.pack(side=tk.LEFT, padx=(8, 0))
        
        self.brand_label = tk.Label(
            brand_frame, 
            text="brAIn", 
            font=('SF Pro Display', 28, 'bold'),
            fg=self.colors['text_primary'],
            bg=self.colors['bg_primary']
        )
        self.brand_label.pack(anchor='w')
        
        # Tagline
        self.tagline_label = tk.Label(
            brand_frame,
            text="AI Memory Layer",
            font=('SF Pro Display', 11),
            fg=self.colors['accent'],
            bg=self.colors['bg_primary']
        )
        self.tagline_label.pack(anchor='w')
        
        # Theme toggle and status
        right_frame = tk.Frame(header_frame, bg=self.colors['bg_primary'])
        right_frame.pack(side=tk.RIGHT, pady=20)
        
        # Theme toggle button
        self.theme_button = tk.Button(
            right_frame,
            text=self.theme_icon,
            font=('SF Pro Display', 16),
            bg=self.colors['button_bg'],
            fg=self.colors['text_primary'],
            relief=tk.FLAT,
            borderwidth=0,
            padx=10,
            pady=5,
            command=self.toggle_theme,
            cursor='hand2'
        )
        self.theme_button.pack(side=tk.LEFT, padx=(0, 10))
        
        # Status indicator
        self.status_label = tk.Label(
            right_frame,
            text="● Online",
            font=('SF Pro Display', 10),
            fg=self.colors['success'],
            bg=self.colors['bg_primary']
        )
        self.status_label.pack(side=tk.LEFT)

    def create_chat_area(self, parent):
        # Chat container
        chat_container = tk.Frame(parent, bg=self.colors['bg_primary'])
        chat_container.pack(fill=tk.BOTH, expand=True, pady=(0, 20))
        
        # Chat display with modern styling
        self.chat_display = scrolledtext.ScrolledText(
            chat_container,
            wrap=tk.WORD,
            state=tk.DISABLED,
            font=('SF Pro Text', 14),
            bg=self.colors['bg_secondary'],
            fg=self.colors['text_primary'],
            selectbackground='#404040' if self.is_dark_mode else '#e0e0e0',
            selectforeground=self.colors['text_primary'],
            insertbackground=self.colors['text_primary'],
            relief=tk.FLAT,
            borderwidth=0,
            padx=20,
            pady=20,
            spacing1=10,
            spacing2=5,
            spacing3=10
        )
        self.chat_display.pack(fill=tk.BOTH, expand=True)
        
        # Add welcome message
        self.add_welcome_message()

    def create_input_area(self, parent):
        input_container = tk.Frame(parent, bg='#1a1a1a')
        input_container.pack(fill=tk.X, pady=(0, 10))
        
        # Input frame with rounded appearance
        input_frame = tk.Frame(input_container, bg='#2a2a2a', relief=tk.FLAT, bd=0)
        input_frame.pack(fill=tk.X, ipady=5)
        
        # Message input
        self.message_input = tk.Text(
            input_frame,
            font=('SF Pro Text', 14),
            bg='#2a2a2a',
            fg='#ffffff',
            insertbackground='#ffffff',
            relief=tk.FLAT,
            borderwidth=0,
            height=3,
            wrap=tk.WORD,
            padx=15,
            pady=10
        )
        self.message_input.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.message_input.bind('<Control-Return>', self.send_message)
        self.message_input.bind('<KeyPress>', self.on_key_press)
        self.message_input.bind('<FocusIn>', self.on_focus_in)
        self.message_input.bind('<FocusOut>', self.on_focus_out)
        
        # Send button
        self.send_button = tk.Button(
            input_frame,
            text="Send",
            font=('SF Pro Display', 12, 'bold'),
            bg='#007AFF',
            fg='#ffffff',
            relief=tk.FLAT,
            borderwidth=0,
            padx=20,
            pady=10,
            command=self.send_message,
            cursor='hand2'
        )
        self.send_button.pack(side=tk.RIGHT, padx=(5, 5), pady=5)
        
        # Set placeholder text after packing
        self.placeholder_text = "Ask brAIn anything... (Ctrl+Enter to send)"
        self.message_input.insert('1.0', self.placeholder_text)
        self.message_input.config(fg='#666666')

    def create_sidebar(self, parent):
        sidebar = tk.Frame(parent, bg='#1a1a1a', width=200)
        sidebar.pack(side=tk.RIGHT, fill=tk.Y, padx=(20, 0))
        sidebar.pack_propagate(False)
        
        # Quick actions
        actions_label = tk.Label(
            sidebar,
            text="Quick Actions",
            font=('SF Pro Display', 14, 'bold'),
            fg='#ffffff',
            bg='#1a1a1a'
        )
        actions_label.pack(pady=(0, 15))
        
        # Action buttons
        actions = [
            ("📋 List Tasks", "list tasks"),
            ("📊 Focus Stats", "focus stats"),
            ("💡 Suggestions", "focus suggestions"),
            ("🔍 Analyze Text", "analyze This is sample text to analyze"),
            ("➕ New Task", "create task New task")
        ]
        
        for text, command in actions:
            btn = tk.Button(
                sidebar,
                text=text,
                font=('SF Pro Text', 11),
                bg='#2a2a2a',
                fg='#ffffff',
                relief=tk.FLAT,
                borderwidth=0,
                padx=15,
                pady=8,
                command=lambda cmd=command: self.quick_action(cmd),
                cursor='hand2',
                anchor='w'
            )
            btn.pack(fill=tk.X, pady=2)

    def add_welcome_message(self):
        welcome_text = """Welcome to brAIn! 🧠

I'm your AI memory layer, designed to help you:
• Manage tasks and stay organized
• Track your focus and productivity
• Analyze text and extract insights
• Remember and understand your digital context

Try asking me to:
• "create task Review project documentation"
• "list tasks"
• "focus stats"
• "analyze Apple Inc. is a technology company"

What would you like to do today?"""
        
        self.add_message("brAIn", welcome_text, is_system=True)

    def add_message(self, sender, message, is_system=False):
        self.chat_display.config(state=tk.NORMAL)
        
        # Timestamp
        timestamp = datetime.now().strftime("%H:%M")
        
        # Configure tags for different message types
        if is_system:
            self.chat_display.tag_configure("system", foreground="#888888", font=('SF Pro Text', 12))
            self.chat_display.insert(tk.END, f"[{timestamp}] ", "system")
            self.chat_display.insert(tk.END, f"{sender}: ", "system")
            self.chat_display.insert(tk.END, f"{message}\n\n", "system")
        else:
            if sender == "You":
                self.chat_display.tag_configure("user", foreground="#007AFF", font=('SF Pro Text', 14, 'bold'))
                self.chat_display.insert(tk.END, f"[{timestamp}] ", "user")
                self.chat_display.insert(tk.END, f"{sender}: ", "user")
                self.chat_display.insert(tk.END, f"{message}\n\n", "user")
            else:
                self.chat_display.tag_configure("assistant", foreground="#ffffff", font=('SF Pro Text', 14))
                self.chat_display.insert(tk.END, f"[{timestamp}] ", "assistant")
                self.chat_display.insert(tk.END, f"{sender}: ", "assistant")
                self.chat_display.insert(tk.END, f"{message}\n\n", "assistant")
        
        self.chat_display.config(state=tk.DISABLED)
        self.chat_display.see(tk.END)

    def on_focus_in(self, event):
        current_text = self.message_input.get('1.0', tk.END).strip()
        if current_text == self.placeholder_text:
            self.message_input.delete('1.0', tk.END)
            self.message_input.config(fg='#ffffff')

    def on_focus_out(self, event):
        current_text = self.message_input.get('1.0', tk.END).strip()
        if not current_text:
            self.message_input.insert('1.0', self.placeholder_text)
            self.message_input.config(fg='#666666')

    def on_key_press(self, event):
        # Auto-resize input area
        self.root.after(1, self.auto_resize_input)

    def auto_resize_input(self):
        # Simple auto-resize logic
        content = self.message_input.get('1.0', tk.END)
        lines = content.count('\n')
        if lines <= 1:
            self.message_input.config(height=3)
        elif lines <= 3:
            self.message_input.config(height=4)
        else:
            self.message_input.config(height=5)

    def quick_action(self, command):
        self.message_input.delete('1.0', tk.END)
        self.message_input.insert('1.0', command)
        self.message_input.config(fg='#ffffff')
        self.send_message()

    def send_message(self, event=None):
        message = self.message_input.get('1.0', tk.END).strip()
        if not message or message == self.placeholder_text:
            return
        
        self.add_message("You", message)
        self.message_input.delete('1.0', tk.END)
        self.message_input.insert('1.0', self.placeholder_text)
        self.message_input.config(fg='#666666')
        
        # Disable send button during processing
        self.send_button.config(state=tk.DISABLED, text="Thinking...")
        
        # Process message in a separate thread
        threading.Thread(target=self.process_message, args=(message,), daemon=True).start()

    def process_message(self, message):
        response = self.generate_response(message)
        self.root.after(0, lambda: self.add_message("brAIn", response))
        self.root.after(0, lambda: self.send_button.config(state=tk.NORMAL, text="Send"))

    def generate_response(self, message):
        message_lower = message.lower()
        
        # Focus management commands
        if "focus stats" in message_lower or "show focus" in message_lower:
            self.focus_manager.end_focus_session()
            self.focus_manager.start_focus_session("brAIn Chatbot")
            stats = self.focus_manager.get_focus_stats()
            return f"📊 **Focus Statistics**\n\n• Total sessions: {stats['total_sessions']}\n• Total time: {stats['total_time']:.2f} seconds\n• Apps used: {len(stats['apps'])}"
        
        # Task management commands
        elif "create task" in message_lower or "add task" in message_lower:
            task_title = message.replace("create task", "").replace("add task", "").strip()
            if task_title:
                task = self.task_manager.create_task(task_title)
                return f"✅ **Task Created**\n\n• Title: {task['title']}\n• ID: {task['id']}\n• Status: Active"
            else:
                return "❌ Please provide a task title."
        
        elif "list tasks" in message_lower or "show tasks" in message_lower:
            tasks = self.task_manager.get_tasks()
            if not tasks:
                return "📋 **No tasks found.**\n\nCreate your first task by saying 'create task [title]'"
            
            task_list = "📋 **Your Tasks**\n\n"
            for task in tasks:
                status = "✅ Completed" if task['completed'] else "⏳ Active"
                task_list += f"• **{task['title']}** (ID: {task['id']}) - {status}\n"
            return task_list
        
        elif "complete task" in message_lower:
            try:
                task_id = int(message.split()[-1])
                if self.task_manager.mark_completed(task_id):
                    return f"✅ **Task {task_id} completed!**"
                else:
                    return f"❌ Task {task_id} not found."
            except ValueError:
                return "❌ Please provide a valid task ID."
        
        # Focus suggestions
        elif "focus suggestions" in message_lower or "suggestions" in message_lower:
            suggestions = self.focus_manager.suggest_focus_improvements()
            if suggestions:
                suggestion_text = "💡 **Focus Suggestions**\n\n"
                for suggestion in suggestions:
                    suggestion_text += f"• {suggestion}\n"
                return suggestion_text
            else:
                return "💡 **No specific suggestions at this time.**\n\nKeep up the good work!"
        
        # NLP processing
        elif "analyze" in message_lower or "tag" in message_lower:
            text_to_analyze = message.replace("analyze", "").replace("tag", "").strip()
            if text_to_analyze:
                tags, summary = tag_and_summarize(text_to_analyze)
                result = "🔍 **Text Analysis**\n\n"
                result += f"**Summary:** {summary}\n\n"
                result += "**Entities Found:**\n"
                for tag, label in tags:
                    result += f"• {tag} ({label})\n"
                return result
            else:
                return "❌ Please provide text to analyze."
        
        # Help command
        elif "help" in message_lower:
            return """🧠 **brAIn Help**

**Task Management:**
• `create task [title]` - Create a new task
• `list tasks` - Show all tasks
• `complete task [id]` - Mark task as done

**Focus & Productivity:**
• `focus stats` - View focus statistics
• `focus suggestions` - Get productivity tips

**Text Analysis:**
• `analyze [text]` - Analyze text with NLP
• `tag [text]` - Extract entities from text

**General:**
• Ask me anything about your tasks or productivity!
• Use the quick action buttons on the right for common commands."""
        
        # Default response
        else:
            return f"🤔 I received your message: '{message}'\n\nI can help with tasks, focus management, and text analysis. Try saying 'help' for more options, or use the quick action buttons!"


def main():
    root = tk.Tk()
    app = ModernChatbotApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
