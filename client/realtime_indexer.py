"""
Real-time indexing system for brAIn - AI Memory Layer.
Automatically captures and indexes new data as it happens.
"""

import os
import time
import threading
import signal
import sys
from pathlib import Path
from typing import Dict, Any, Optional, List
from datetime import datetime, timedelta
import json

from .config import config_manager
from .indexer import BrainIndexer
from .browser_capture import BrowserCapture
from .terminal_capture import TerminalCapture
from .app_usage_capture import AppUsageCapture
from .clipboard_capture import ClipboardCapture


class RealTimeIndexer:
    """Real-time indexing system that monitors and indexes new data automatically."""
    
    def __init__(self):
        self.config = config_manager.config
        self.is_running = False
        self.threads = {}
        self.indexer = BrainIndexer()
        
        # Initialize capture systems
        self.browser_capture = BrowserCapture()
        self.terminal_capture = TerminalCapture()
        self.app_usage_capture = AppUsageCapture()
        self.clipboard_capture = ClipboardCapture()
        
        # Configuration
        self.indexing_intervals = {
            'browser': 300,      # 5 minutes
            'terminal': 180,     # 3 minutes
            'apps': 60,          # 1 minute
            'clipboard': 30      # 30 seconds
        }
        
        # State tracking
        self.last_indexed = {
            'browser': datetime.now() - timedelta(hours=1),
            'terminal': datetime.now() - timedelta(hours=1),
            'apps': datetime.now() - timedelta(minutes=10),
            'clipboard': datetime.now() - timedelta(minutes=5)
        }
        
        # Statistics
        self.stats = {
            'total_indexed': 0,
            'browser_items': 0,
            'terminal_commands': 0,
            'app_sessions': 0,
            'clipboard_items': 0,
            'start_time': None,
            'last_activity': None
        }
        
        # Setup signal handlers for graceful shutdown
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)
    
    def _signal_handler(self, signum, frame):
        """Handle shutdown signals gracefully."""
        print(f"\n🛑 Received signal {signum}, shutting down gracefully...")
        self.stop()
        sys.exit(0)
    
    def start(self, enable_browser: bool = True, enable_terminal: bool = True, 
              enable_apps: bool = True, enable_clipboard: bool = True):
        """Start real-time indexing."""
        if self.is_running:
            print("⚠️ Real-time indexing is already running!")
            return
        
        self.is_running = True
        self.stats['start_time'] = datetime.now()
        
        print("🚀 Starting brAIn Real-time Indexer...")
        print(f"📊 Monitoring: Browser={enable_browser}, Terminal={enable_terminal}, Apps={enable_apps}, Clipboard={enable_clipboard}")
        print("💡 Press Ctrl+C to stop")
        print()
        
        # Start monitoring threads
        if enable_browser:
            self._start_browser_monitoring()
        
        if enable_terminal:
            self._start_terminal_monitoring()
        
        if enable_apps:
            self._start_app_monitoring()
        
        if enable_clipboard:
            self._start_clipboard_monitoring()
        
        # Start status reporting thread
        self._start_status_reporter()
        
        # Keep main thread alive
        try:
            while self.is_running:
                time.sleep(1)
        except KeyboardInterrupt:
            self.stop()
    
    def stop(self):
        """Stop real-time indexing."""
        if not self.is_running:
            return
        
        print("\n🛑 Stopping real-time indexing...")
        self.is_running = False
        
        # Stop all threads
        for name, thread in self.threads.items():
            if thread and thread.is_alive():
                print(f"⏹️ Stopping {name} monitoring...")
                thread.join(timeout=2)
        
        # Stop clipboard monitoring
        self.clipboard_capture.stop_monitoring()
        
        # Save final stats
        self._save_stats()
        
        print("✅ Real-time indexing stopped!")
        self._print_final_stats()
    
    def _start_browser_monitoring(self):
        """Start browser history monitoring thread."""
        def monitor_browser():
            while self.is_running:
                try:
                    # Check if it's time to index
                    if self._should_index('browser'):
                        print("🌐 Indexing new browser history...")
                        stats = self.indexer.index_browser_history(days_back=1)
                        self.stats['browser_items'] += stats.get('indexed_items', 0)
                        self.stats['total_indexed'] += stats.get('total_chunks', 0)
                        self.last_indexed['browser'] = datetime.now()
                        self.stats['last_activity'] = datetime.now()
                        
                        if stats.get('indexed_items', 0) > 0:
                            print(f"✅ Indexed {stats['indexed_items']} new browser items")
                    
                    time.sleep(self.indexing_intervals['browser'])
                except Exception as e:
                    print(f"❌ Browser monitoring error: {e}")
                    time.sleep(60)  # Wait longer on error
        
        thread = threading.Thread(target=monitor_browser, daemon=True, name="browser-monitor")
        thread.start()
        self.threads['browser'] = thread
    
    def _start_terminal_monitoring(self):
        """Start terminal history monitoring thread."""
        def monitor_terminal():
            while self.is_running:
                try:
                    # Check if it's time to index
                    if self._should_index('terminal'):
                        print("💻 Indexing new terminal commands...")
                        stats = self.indexer.index_terminal_history(days_back=1)
                        self.stats['terminal_commands'] += stats.get('indexed_commands', 0)
                        self.stats['total_indexed'] += stats.get('total_chunks', 0)
                        self.last_indexed['terminal'] = datetime.now()
                        self.stats['last_activity'] = datetime.now()
                        
                        if stats.get('indexed_commands', 0) > 0:
                            print(f"✅ Indexed {stats['indexed_commands']} new terminal commands")
                    
                    time.sleep(self.indexing_intervals['terminal'])
                except Exception as e:
                    print(f"❌ Terminal monitoring error: {e}")
                    time.sleep(60)  # Wait longer on error
        
        thread = threading.Thread(target=monitor_terminal, daemon=True, name="terminal-monitor")
        thread.start()
        self.threads['terminal'] = thread
    
    def _start_app_monitoring(self):
        """Start application usage monitoring thread."""
        def monitor_apps():
            while self.is_running:
                try:
                    # Check if it's time to index
                    if self._should_index('apps'):
                        print("📱 Indexing new app usage...")
                        stats = self.indexer.index_app_usage(hours_back=1)
                        self.stats['app_sessions'] += stats.get('indexed_apps', 0)
                        self.stats['total_indexed'] += stats.get('total_chunks', 0)
                        self.last_indexed['apps'] = datetime.now()
                        self.stats['last_activity'] = datetime.now()
                        
                        if stats.get('indexed_apps', 0) > 0:
                            print(f"✅ Indexed {stats['indexed_apps']} new app sessions")
                    
                    time.sleep(self.indexing_intervals['apps'])
                except Exception as e:
                    print(f"❌ App monitoring error: {e}")
                    time.sleep(60)  # Wait longer on error
        
        thread = threading.Thread(target=monitor_apps, daemon=True, name="app-monitor")
        thread.start()
        self.threads['apps'] = thread
    
    def _start_clipboard_monitoring(self):
        """Start clipboard monitoring."""
        try:
            self.clipboard_capture.start_monitoring(interval=10)  # Check every 10 seconds
            
            def monitor_clipboard():
                while self.is_running:
                    try:
                        # Check if it's time to index
                        if self._should_index('clipboard'):
                            print("📋 Indexing new clipboard items...")
                            stats = self.indexer.index_clipboard_history(hours_back=1)
                            self.stats['clipboard_items'] += stats.get('indexed_items', 0)
                            self.stats['total_indexed'] += stats.get('total_chunks', 0)
                            self.last_indexed['clipboard'] = datetime.now()
                            self.stats['last_activity'] = datetime.now()
                            
                            if stats.get('indexed_items', 0) > 0:
                                print(f"✅ Indexed {stats['indexed_items']} new clipboard items")
                        
                        time.sleep(self.indexing_intervals['clipboard'])
                    except Exception as e:
                        print(f"❌ Clipboard monitoring error: {e}")
                        time.sleep(60)  # Wait longer on error
            
            thread = threading.Thread(target=monitor_clipboard, daemon=True, name="clipboard-monitor")
            thread.start()
            self.threads['clipboard'] = thread
            
        except Exception as e:
            print(f"❌ Failed to start clipboard monitoring: {e}")
    
    def _start_status_reporter(self):
        """Start status reporting thread."""
        def report_status():
            while self.is_running:
                try:
                    time.sleep(300)  # Report every 5 minutes
                    if self.is_running:
                        self._print_status()
                except Exception as e:
                    print(f"❌ Status reporting error: {e}")
        
        thread = threading.Thread(target=report_status, daemon=True, name="status-reporter")
        thread.start()
        self.threads['status'] = thread
    
    def _should_index(self, data_type: str) -> bool:
        """Check if it's time to index a specific data type."""
        if not self.is_running:
            return False
        
        last_time = self.last_indexed.get(data_type, datetime.now() - timedelta(hours=1))
        interval = self.indexing_intervals.get(data_type, 300)
        
        return (datetime.now() - last_time).total_seconds() >= interval
    
    def _print_status(self):
        """Print current status."""
        if not self.is_running:
            return
        
        uptime = datetime.now() - self.stats['start_time'] if self.stats['start_time'] else timedelta(0)
        last_activity = self.stats['last_activity']
        
        print(f"\n📊 [bold]brAIn Real-time Status[/bold]")
        print(f"⏱️ Uptime: {uptime}")
        print(f"📈 Total indexed: {self.stats['total_indexed']}")
        print(f"🌐 Browser items: {self.stats['browser_items']}")
        print(f"💻 Terminal commands: {self.stats['terminal_commands']}")
        print(f"📱 App sessions: {self.stats['app_sessions']}")
        print(f"📋 Clipboard items: {self.stats['clipboard_items']}")
        if last_activity:
            print(f"🔄 Last activity: {last_activity.strftime('%H:%M:%S')}")
        print()
    
    def _print_final_stats(self):
        """Print final statistics."""
        if not self.stats['start_time']:
            return
        
        uptime = datetime.now() - self.stats['start_time']
        
        print(f"\n📊 [bold]Final Statistics[/bold]")
        print(f"⏱️ Total uptime: {uptime}")
        print(f"📈 Total items indexed: {self.stats['total_indexed']}")
        print(f"🌐 Browser items: {self.stats['browser_items']}")
        print(f"💻 Terminal commands: {self.stats['terminal_commands']}")
        print(f"📱 App sessions: {self.stats['app_sessions']}")
        print(f"📋 Clipboard items: {self.stats['clipboard_items']}")
        print()
    
    def _save_stats(self):
        """Save statistics to file."""
        try:
            stats_file = self.config.data_dir / "realtime_stats.json"
            stats_data = {
                **self.stats,
                'start_time': self.stats['start_time'].isoformat() if self.stats['start_time'] else None,
                'last_activity': self.stats['last_activity'].isoformat() if self.stats['last_activity'] else None,
                'last_indexed': {k: v.isoformat() for k, v in self.last_indexed.items()}
            }
            
            with open(stats_file, 'w') as f:
                json.dump(stats_data, f, indent=2)
        except Exception as e:
            print(f"❌ Error saving stats: {e}")
    
    def get_status(self) -> Dict[str, Any]:
        """Get current status information."""
        uptime = datetime.now() - self.stats['start_time'] if self.stats['start_time'] else timedelta(0)
        
        return {
            'is_running': self.is_running,
            'uptime_seconds': uptime.total_seconds(),
            'stats': self.stats.copy(),
            'last_indexed': {k: v.isoformat() for k, v in self.last_indexed.items()},
            'threads': {name: thread.is_alive() if thread else False for name, thread in self.threads.items()}
        }
    
    def force_index_all(self):
        """Force immediate indexing of all data types."""
        print("🔄 Force indexing all data types...")
        
        # Index browser history
        print("🌐 Indexing browser history...")
        browser_stats = self.indexer.index_browser_history(days_back=1)
        self.stats['browser_items'] += browser_stats.get('indexed_items', 0)
        
        # Index terminal history
        print("💻 Indexing terminal history...")
        terminal_stats = self.indexer.index_terminal_history(days_back=1)
        self.stats['terminal_commands'] += terminal_stats.get('indexed_commands', 0)
        
        # Index app usage
        print("📱 Indexing app usage...")
        app_stats = self.indexer.index_app_usage(hours_back=24)
        self.stats['app_sessions'] += app_stats.get('indexed_apps', 0)
        
        # Index clipboard history
        print("📋 Indexing clipboard history...")
        clipboard_stats = self.indexer.index_clipboard_history(hours_back=24)
        self.stats['clipboard_items'] += clipboard_stats.get('indexed_items', 0)
        
        # Update totals
        total_new = (browser_stats.get('total_chunks', 0) + 
                    terminal_stats.get('total_chunks', 0) + 
                    app_stats.get('total_chunks', 0) + 
                    clipboard_stats.get('total_chunks', 0))
        
        self.stats['total_indexed'] += total_new
        self.stats['last_activity'] = datetime.now()
        
        print(f"✅ Force indexing complete! Added {total_new} new items.")
        return total_new
