"""
Command-line interface for brAIn - AI Memory Layer.
"""

import typer
from datetime import datetime
from rich.console import Console
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.panel import Panel
from rich.text import Text

from .indexer import BrainIndexer
from .retriever import BrainRetriever
from .config import config_manager
from .realtime_indexer import RealTimeIndexer
from .unified_storage import UnifiedStorage

# Initialize Typer app
app = typer.Typer(
    name="brain",
    help="🧠 brAIn - AI Memory Layer for Your Computer",
    add_completion=False,
    rich_markup_mode="rich"
)

# Initialize Rich console
console = Console()


@app.command()
def index(
    path: str = typer.Argument(".", help="Directory path to index"),
    recursive: bool = typer.Option(True, "--recursive/--no-recursive", help="Index subdirectories"),
    force: bool = typer.Option(False, "--force", help="Force reindexing of all files"),
    verbose: bool = typer.Option(False, "--verbose", "-v", help="Verbose output")
):
    """Index files in a directory for semantic search."""
    
    if not config_manager.is_configured():
        console.print("❌ [red]No OpenAI API key found.[/red]")
        console.print("Set OPENAI_API_KEY environment variable or configure in ~/.brain/config.json")
        raise typer.Exit(1)
    
    console.print(f"🧠 [bold blue]brAIn File Indexer[/bold blue]")
    console.print(f"📁 Path: {path}")
    console.print(f"🔄 Recursive: {recursive}")
    console.print()
    
    try:
        indexer = BrainIndexer()
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console
        ) as progress:
            progress.add_task("Indexing files...", total=None)
            
            stats = indexer.index_directory(path, recursive, force)
        
        # Display results
        table = Table(title="Indexing Results")
        table.add_column("Metric", style="cyan")
        table.add_column("Count", style="green")
        
        table.add_row("Files Found", str(stats["total_files"]))
        table.add_row("Files Indexed", str(stats["indexed_files"]))
        table.add_row("Chunks Created", str(stats["total_chunks"]))
        if stats["failed_files"] > 0:
            table.add_row("Failed Files", str(stats["failed_files"]), style="red")
        
        console.print(table)
        
        if verbose:
            collection_stats = indexer.get_collection_stats()
            console.print(f"\n📊 [bold]Collection Stats:[/bold]")
            console.print(f"Total chunks: {collection_stats.get('total_chunks', 0)}")
            console.print(f"Model: {collection_stats.get('embedding_model', 'unknown')}")
        
    except Exception as e:
        console.print(f"❌ [red]Error during indexing: {e}[/red]")
        raise typer.Exit(1)


@app.command()
def index_browser(
    days_back: int = typer.Option(7, "--days", "-d", help="Number of days to look back"),
    verbose: bool = typer.Option(False, "--verbose", "-v", help="Verbose output")
):
    """Index browser history from Safari and Chrome."""
    
    if not config_manager.is_configured():
        console.print("❌ [red]No OpenAI API key found.[/red]")
        console.print("Set OPENAI_API_KEY environment variable or configure in ~/.brain/config.json")
        raise typer.Exit(1)
    
    console.print(f"🧠 [bold blue]brAIn Browser History Indexer[/bold blue]")
    console.print(f"📅 Looking back: {days_back} days")
    console.print()
    
    try:
        indexer = BrainIndexer()
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console
        ) as progress:
            progress.add_task("Capturing browser history...", total=None)
            
            stats = indexer.index_browser_history(days_back)
        
        # Display results
        table = Table(title="Browser History Indexing Results")
        table.add_column("Metric", style="cyan")
        table.add_column("Count", style="green")
        
        table.add_row("Items Found", str(stats["total_items"]))
        table.add_row("Items Indexed", str(stats["indexed_items"]))
        table.add_row("Chunks Created", str(stats["total_chunks"]))
        if stats["failed_items"] > 0:
            table.add_row("Failed Items", str(stats["failed_items"]), style="red")
        
        console.print(table)
        
        if verbose:
            collection_stats = indexer.get_collection_stats()
            console.print(f"\n📊 [bold]Collection Stats:[/bold]")
            console.print(f"Total chunks: {collection_stats.get('total_chunks', 0)}")
            console.print(f"Model: {collection_stats.get('embedding_model', 'unknown')}")
        
    except Exception as e:
        console.print(f"❌ [red]Error during browser history indexing: {e}[/red]")
        raise typer.Exit(1)


@app.command()
def index_terminal(
    days_back: int = typer.Option(7, "--days", "-d", help="Number of days to look back"),
    verbose: bool = typer.Option(False, "--verbose", "-v", help="Verbose output")
):
    """Index terminal command history from bash, zsh, and fish."""
    
    if not config_manager.is_configured():
        console.print("❌ [red]No OpenAI API key found.[/red]")
        console.print("Set OPENAI_API_KEY environment variable or configure in ~/.brain/config.json")
        raise typer.Exit(1)
    
    console.print(f"🧠 [bold blue]brAIn Terminal History Indexer[/bold blue]")
    console.print(f"📅 Looking back: {days_back} days")
    console.print()
    
    try:
        indexer = BrainIndexer()
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console
        ) as progress:
            progress.add_task("Capturing terminal history...", total=None)
            
            stats = indexer.index_terminal_history(days_back)
        
        # Display results
        table = Table(title="Terminal History Indexing Results")
        table.add_column("Metric", style="cyan")
        table.add_column("Count", style="green")
        
        table.add_row("Commands Found", str(stats["total_commands"]))
        table.add_row("Commands Indexed", str(stats["indexed_commands"]))
        table.add_row("Chunks Created", str(stats["total_chunks"]))
        if stats["failed_commands"] > 0:
            table.add_row("Failed Commands", str(stats["failed_commands"]), style="red")
        
        console.print(table)
        
        if verbose:
            collection_stats = indexer.get_collection_stats()
            console.print(f"\n📊 [bold]Collection Stats:[/bold]")
            console.print(f"Total chunks: {collection_stats.get('total_chunks', 0)}")
            console.print(f"Model: {collection_stats.get('embedding_model', 'unknown')}")
        
    except Exception as e:
        console.print(f"❌ [red]Error during terminal history indexing: {e}[/red]")
        raise typer.Exit(1)


@app.command()
def index_apps(
    hours_back: int = typer.Option(24, "--hours", "-h", help="Number of hours to look back"),
    verbose: bool = typer.Option(False, "--verbose", "-v", help="Verbose output")
):
    """Index application usage data."""
    
    if not config_manager.is_configured():
        console.print("❌ [red]No OpenAI API key found.[/red]")
        console.print("Set OPENAI_API_KEY environment variable or configure in ~/.brain/config.json")
        raise typer.Exit(1)
    
    console.print(f"🧠 [bold blue]brAIn App Usage Indexer[/bold blue]")
    console.print(f"⏰ Looking back: {hours_back} hours")
    console.print()
    
    try:
        indexer = BrainIndexer()
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console
        ) as progress:
            progress.add_task("Capturing app usage data...", total=None)
            
            stats = indexer.index_app_usage(hours_back)
        
        # Display results
        table = Table(title="App Usage Indexing Results")
        table.add_column("Metric", style="cyan")
        table.add_column("Count", style="green")
        
        table.add_row("Apps Found", str(stats["total_apps"]))
        table.add_row("Apps Indexed", str(stats["indexed_apps"]))
        table.add_row("Chunks Created", str(stats["total_chunks"]))
        if stats["failed_apps"] > 0:
            table.add_row("Failed Apps", str(stats["failed_apps"]), style="red")
        
        console.print(table)
        
        if verbose:
            collection_stats = indexer.get_collection_stats()
            console.print(f"\n📊 [bold]Collection Stats:[/bold]")
            console.print(f"Total chunks: {collection_stats.get('total_chunks', 0)}")
            console.print(f"Model: {collection_stats.get('embedding_model', 'unknown')}")
        
    except Exception as e:
        console.print(f"❌ [red]Error during app usage indexing: {e}[/red]")
        raise typer.Exit(1)


@app.command()
def index_clipboard(
    hours_back: int = typer.Option(24, "--hours", "-h", help="Number of hours to look back"),
    verbose: bool = typer.Option(False, "--verbose", "-v", help="Verbose output")
):
    """Index clipboard history."""
    
    if not config_manager.is_configured():
        console.print("❌ [red]No OpenAI API key found.[/red]")
        console.print("Set OPENAI_API_KEY environment variable or configure in ~/.brain/config.json")
        raise typer.Exit(1)
    
    console.print(f"🧠 [bold blue]brAIn Clipboard History Indexer[/bold blue]")
    console.print(f"⏰ Looking back: {hours_back} hours")
    console.print()
    
    try:
        indexer = BrainIndexer()
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console
        ) as progress:
            progress.add_task("Capturing clipboard history...", total=None)
            
            stats = indexer.index_clipboard_history(hours_back)
        
        # Display results
        table = Table(title="Clipboard History Indexing Results")
        table.add_column("Metric", style="cyan")
        table.add_column("Count", style="green")
        
        table.add_row("Items Found", str(stats["total_items"]))
        table.add_row("Items Indexed", str(stats["indexed_items"]))
        table.add_row("Chunks Created", str(stats["total_chunks"]))
        if stats["failed_items"] > 0:
            table.add_row("Failed Items", str(stats["failed_items"]), style="red")
        
        console.print(table)
        
        if verbose:
            collection_stats = indexer.get_collection_stats()
            console.print(f"\n📊 [bold]Collection Stats:[/bold]")
            console.print(f"Total chunks: {collection_stats.get('total_chunks', 0)}")
            console.print(f"Model: {collection_stats.get('embedding_model', 'unknown')}")
        
    except Exception as e:
        console.print(f"❌ [red]Error during clipboard history indexing: {e}[/red]")
        raise typer.Exit(1)


@app.command()
def clipboard_list(
    count: int = typer.Option(10, "--count", "-c", help="Number of recent items to show"),
    content_type: str = typer.Option(None, "--type", "-t", help="Filter by content type (url, code, text, etc.)"),
    search: str = typer.Option(None, "--search", "-s", help="Search for specific content")
):
    """Show recent clipboard items."""
    
    try:
        from .clipboard_capture import ClipboardCapture
        clipboard = ClipboardCapture()
        
        console.print(f"📋 [bold blue]Recent Clipboard Items[/bold blue]")
        console.print()
        
        if search:
            items = clipboard.search_history(search)
            console.print(f"🔍 Search results for '{search}':")
        else:
            items = clipboard.get_recent_items(count, content_type)
            if content_type:
                console.print(f"📝 Showing {count} recent {content_type} items:")
            else:
                console.print(f"📝 Showing {count} recent items:")
        
        if not items:
            console.print("No clipboard items found.", style="yellow")
            return
        
        for i, item in enumerate(items, 1):
            # Truncate long content
            content_preview = item.content
            if len(content_preview) > 80:
                content_preview = content_preview[:77] + "..."
            
            # Color code by content type
            type_colors = {
                'url': 'blue',
                'code': 'green',
                'file_path': 'magenta',
                'email': 'cyan',
                'text': 'white'
            }
            color = type_colors.get(item.content_type, 'white')
            
            console.print(f"{i:2d}. [{color}]{item.content_type}[/{color}] {content_preview}")
            console.print(f"    📱 {item.source_app} • {item.timestamp.strftime('%H:%M')} • {item.length} chars")
            console.print()
        
        # Show stats
        stats = clipboard.get_history_stats()
        console.print(f"📊 Total items in history: {stats['total_items']}")
        
    except Exception as e:
        console.print(f"❌ [red]Error getting clipboard history: {e}[/red]")
        raise typer.Exit(1)


@app.command()
def clipboard_monitor(
    start: bool = typer.Option(True, "--start/--stop", help="Start or stop clipboard monitoring")
):
    """Start or stop clipboard monitoring."""
    
    try:
        from .clipboard_capture import ClipboardCapture
        clipboard = ClipboardCapture()
        
        if start:
            clipboard.start_monitoring()
            console.print("✅ [green]Clipboard monitoring started![/green]")
            console.print("📋 Your clipboard will be monitored in the background.")
            console.print("Use 'brain clipboard-monitor --stop' to stop monitoring.")
        else:
            clipboard.stop_monitoring()
            console.print("✅ [green]Clipboard monitoring stopped![/green]")
        
    except Exception as e:
        console.print(f"❌ [red]Error with clipboard monitoring: {e}[/red]")
        raise typer.Exit(1)


@app.command()
def realtime_start(
    browser: bool = typer.Option(True, "--browser/--no-browser", help="Enable browser monitoring"),
    terminal: bool = typer.Option(True, "--terminal/--no-terminal", help="Enable terminal monitoring"),
    apps: bool = typer.Option(True, "--apps/--no-apps", help="Enable app usage monitoring"),
    clipboard: bool = typer.Option(True, "--clipboard/--no-clipboard", help="Enable clipboard monitoring")
):
    """Start real-time indexing system."""
    
    if not config_manager.is_configured():
        console.print("❌ [red]No OpenAI API key found.[/red]")
        console.print("Set OPENAI_API_KEY environment variable or configure in ~/.brain/config.json")
        raise typer.Exit(1)
    
    try:
        realtime_indexer = RealTimeIndexer()
        realtime_indexer.start(
            enable_browser=browser,
            enable_terminal=terminal,
            enable_apps=apps,
            enable_clipboard=clipboard
        )
    except KeyboardInterrupt:
        console.print("\n🛑 Real-time indexing stopped by user.")
    except Exception as e:
        console.print(f"❌ [red]Error starting real-time indexing: {e}[/red]")
        raise typer.Exit(1)


@app.command()
def realtime_status():
    """Show real-time indexing status."""
    
    try:
        realtime_indexer = RealTimeIndexer()
        status = realtime_indexer.get_status()
        
        console.print(f"🚀 [bold blue]brAIn Real-time Indexer Status[/bold blue]")
        console.print()
        
        # Status table
        table = Table(title="Monitoring Status")
        table.add_column("Component", style="cyan")
        table.add_column("Status", style="green")
        table.add_column("Last Indexed", style="yellow")
        
        for component, last_time in status['last_indexed'].items():
            if last_time:
                last_dt = datetime.fromisoformat(last_time)
                time_ago = datetime.now() - last_dt
                if time_ago.total_seconds() < 60:
                    time_str = f"{int(time_ago.total_seconds())}s ago"
                elif time_ago.total_seconds() < 3600:
                    time_str = f"{int(time_ago.total_seconds()/60)}m ago"
                else:
                    time_str = f"{int(time_ago.total_seconds()/3600)}h ago"
            else:
                time_str = "Never"
            
            is_running = status['threads'].get(component, False)
            status_icon = "🟢" if is_running else "🔴"
            
            table.add_row(component.title(), f"{status_icon} {'Running' if is_running else 'Stopped'}", time_str)
        
        console.print(table)
        console.print()
        
        # Statistics
        stats = status['stats']
        if stats['start_time']:
            uptime = datetime.now() - datetime.fromisoformat(stats['start_time'])
            console.print(f"⏱️ [bold]Uptime:[/bold] {uptime}")
        
        console.print(f"📈 [bold]Total Indexed:[/bold] {stats['total_indexed']}")
        console.print(f"🌐 [bold]Browser Items:[/bold] {stats['browser_items']}")
        console.print(f"💻 [bold]Terminal Commands:[/bold] {stats['terminal_commands']}")
        console.print(f"📱 [bold]App Sessions:[/bold] {stats['app_sessions']}")
        console.print(f"📋 [bold]Clipboard Items:[/bold] {stats['clipboard_items']}")
        
        if stats['last_activity']:
            last_activity = datetime.fromisoformat(stats['last_activity'])
            console.print(f"🔄 [bold]Last Activity:[/bold] {last_activity.strftime('%H:%M:%S')}")
        
    except Exception as e:
        console.print(f"❌ [red]Error getting real-time status: {e}[/red]")
        raise typer.Exit(1)


@app.command()
def realtime_force_index():
    """Force immediate indexing of all data types."""
    
    if not config_manager.is_configured():
        console.print("❌ [red]No OpenAI API key found.[/red]")
        console.print("Set OPENAI_API_KEY environment variable or configure in ~/.brain/config.json")
        raise typer.Exit(1)
    
    console.print("🔄 [bold blue]Force Indexing All Data Types[/bold blue]")
    console.print()
    
    try:
        realtime_indexer = RealTimeIndexer()
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console
        ) as progress:
            progress.add_task("Force indexing all data...", total=None)
            
            total_new = realtime_indexer.force_index_all()
        
        console.print(f"\n✅ [green]Force indexing complete![/green]")
        console.print(f"📈 Added {total_new} new items to your memory.")
        
    except Exception as e:
        console.print(f"❌ [red]Error during force indexing: {e}[/red]")
        raise typer.Exit(1)


@app.command()
def unified_stats():
    """Show comprehensive statistics from unified storage."""
    
    try:
        unified_storage = UnifiedStorage()
        stats = unified_storage.get_statistics()
        
        console.print(f"🧠 [bold blue]brAIn Unified Memory Statistics[/bold blue]")
        console.print()
        
        # Overview table
        overview_table = Table(title="Memory Overview")
        overview_table.add_column("Metric", style="cyan")
        overview_table.add_column("Count", style="green")
        
        overview_table.add_row("Total Items", str(stats.get('total_items', 0)))
        overview_table.add_row("Source Types", str(len(stats.get('by_source_type', {}))))
        overview_table.add_row("Content Types", str(len(stats.get('by_content_type', {}))))
        overview_table.add_row("Domains", str(len(stats.get('by_domain', {}))))
        overview_table.add_row("Apps", str(len(stats.get('by_app', {}))))
        
        console.print(overview_table)
        console.print()
        
        # Source types breakdown
        if stats.get('by_source_type'):
            source_table = Table(title="By Source Type")
            source_table.add_column("Source Type", style="cyan")
            source_table.add_column("Count", style="green")
            source_table.add_column("Percentage", style="yellow")
            
            total = stats['total_items']
            for source_type, count in sorted(stats['by_source_type'].items(), key=lambda x: x[1], reverse=True):
                percentage = (count / total * 100) if total > 0 else 0
                source_table.add_row(source_type.title(), str(count), f"{percentage:.1f}%")
            
            console.print(source_table)
            console.print()
        
        # Content types breakdown
        if stats.get('by_content_type'):
            content_table = Table(title="By Content Type")
            content_table.add_column("Content Type", style="cyan")
            content_table.add_column("Count", style="green")
            
            for content_type, count in sorted(stats['by_content_type'].items(), key=lambda x: x[1], reverse=True):
                content_table.add_row(content_type.title(), str(count))
            
            console.print(content_table)
            console.print()
        
        # Top domains (for browser data)
        if stats.get('by_domain'):
            domain_table = Table(title="Top Domains")
            domain_table.add_column("Domain", style="cyan")
            domain_table.add_column("Visits", style="green")
            
            for domain, count in sorted(stats['by_domain'].items(), key=lambda x: x[1], reverse=True)[:10]:
                domain_table.add_row(domain, str(count))
            
            console.print(domain_table)
            console.print()
        
        # Top apps
        if stats.get('by_app'):
            app_table = Table(title="Top Apps")
            app_table.add_column("App", style="cyan")
            app_table.add_column("Sessions", style="green")
            
            for app, count in sorted(stats['by_app'].items(), key=lambda x: x[1], reverse=True)[:10]:
                app_table.add_row(app, str(count))
            
            console.print(app_table)
            console.print()
        
        # Most accessed items
        if stats.get('most_accessed'):
            accessed_table = Table(title="Most Accessed Items")
            accessed_table.add_column("Item", style="cyan")
            accessed_table.add_column("Type", style="green")
            accessed_table.add_column("Access Count", style="yellow")
            accessed_table.add_column("Preview", style="white")
            
            for item in stats['most_accessed'][:5]:
                preview = item['content_preview'][:50] + "..." if len(item['content_preview']) > 50 else item['content_preview']
                accessed_table.add_row(
                    item['id'],
                    item['source_type'],
                    str(item['access_count']),
                    preview
                )
            
            console.print(accessed_table)
        
    except Exception as e:
        console.print(f"❌ [red]Error getting unified statistics: {e}[/red]")
        raise typer.Exit(1)


@app.command()
def unified_migrate():
    """Migrate existing data to unified storage."""
    
    if not config_manager.is_configured():
        console.print("❌ [red]No OpenAI API key found.[/red]")
        console.print("Set OPENAI_API_KEY environment variable or configure in ~/.brain/config.json")
        raise typer.Exit(1)
    
    console.print("🔄 [bold blue]Migrating to Unified Storage[/bold blue]")
    console.print()
    
    try:
        unified_storage = UnifiedStorage()
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console
        ) as progress:
            progress.add_task("Migrating existing data...", total=None)
            
            migration_stats = unified_storage.migrate_existing_data()
        
        # Display results
        table = Table(title="Migration Results")
        table.add_column("Data Type", style="cyan")
        table.add_column("Items Migrated", style="green")
        
        table.add_row("Files", str(migration_stats.get('files_migrated', 0)))
        table.add_row("Browser Items", str(migration_stats.get('browser_items_migrated', 0)))
        table.add_row("Terminal Commands", str(migration_stats.get('terminal_commands_migrated', 0)))
        table.add_row("App Sessions", str(migration_stats.get('app_sessions_migrated', 0)))
        table.add_row("Clipboard Items", str(migration_stats.get('clipboard_items_migrated', 0)))
        
        if migration_stats.get('errors', 0) > 0:
            table.add_row("Errors", str(migration_stats['errors']), style="red")
        
        console.print(table)
        
        total_migrated = sum([
            migration_stats.get('files_migrated', 0),
            migration_stats.get('browser_items_migrated', 0),
            migration_stats.get('terminal_commands_migrated', 0),
            migration_stats.get('app_sessions_migrated', 0),
            migration_stats.get('clipboard_items_migrated', 0)
        ])
        
        console.print(f"\n✅ [green]Migration complete![/green]")
        console.print(f"📈 Migrated {total_migrated} items to unified storage.")
        
    except Exception as e:
        console.print(f"❌ [red]Error during migration: {e}[/red]")
        raise typer.Exit(1)


@app.command()
def unified_clear():
    """Clear all data from unified storage."""
    
    try:
        unified_storage = UnifiedStorage()
        unified_storage.clear_all_data()
        console.print("✅ [green]All data cleared from unified storage![/green]")
        
    except Exception as e:
        console.print(f"❌ [red]Error clearing unified storage: {e}[/red]")
        raise typer.Exit(1)


@app.command(context_settings={"allow_extra_args": True, "ignore_unknown_options": True})
def ask(
    ctx: typer.Context,
    top_k: int = typer.Option(5, "--top-k", "-k", help="Number of relevant chunks to use"),
    verbose: bool = typer.Option(False, "--verbose", "-v", help="Show detailed sources")
):
    """Ask a question about your indexed files."""
    
    if not config_manager.is_configured():
        console.print("❌ [red]No OpenAI API key found.[/red]")
        console.print("Set OPENAI_API_KEY environment variable or configure in ~/.brain/config.json")
        raise typer.Exit(1)
    
    # Extract query from context
    query = " ".join(ctx.args)
    if not query:
        console.print("❌ [red]Please provide a question.[/red]")
        console.print("Example: brain ask what files contain authentication logic")
        raise typer.Exit(1)
    
    console.print(f"🧠 [bold blue]brAIn Query[/bold blue]")
    console.print(f"❓ Question: {query}")
    console.print()
    
    try:
        retriever = BrainRetriever()
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console
        ) as progress:
            progress.add_task("Searching your memory...", total=None)
            
            answer, sources = retriever.ask(query, top_k=top_k)
        
        # Display answer
        answer_panel = Panel(
            answer,
            title="[bold green]brAIn Answer[/bold green]",
            border_style="green"
        )
        console.print(answer_panel)
        
        # Display sources
        if sources:
            console.print(f"\n[bold]Sources:[/bold]")
            for i, source in enumerate(sources, 1):
                source_text = f"{i}. {source.file_name} (chunk {source.chunk_index}) - {source.similarity_score:.3f}"
                if verbose:
                    source_text += f"\n   {source.file_path}"
                console.print(source_text)
        
    except Exception as e:
        console.print(f"❌ [red]Error during query: {e}[/red]")
        raise typer.Exit(1)


@app.command()
def stats():
    """Show statistics about your indexed data."""
    
    try:
        indexer = BrainIndexer()
        stats = indexer.get_collection_stats()
        
        console.print(f"🧠 [bold blue]brAIn Statistics[/bold blue]")
        console.print()
        
        table = Table(title="Collection Statistics")
        table.add_column("Metric", style="cyan")
        table.add_column("Value", style="green")
        
        table.add_row("Total Chunks", str(stats.get("total_chunks", 0)))
        table.add_row("Embedding Model", stats.get("embedding_model", "Unknown"))
        table.add_row("ChromaDB Path", stats.get("chroma_path", "Unknown"))
        
        console.print(table)
        
    except Exception as e:
        console.print(f"❌ [red]Error getting statistics: {e}[/red]")
        raise typer.Exit(1)


@app.command()
def clear():
    """Clear the entire index."""
    
    if typer.confirm("Are you sure you want to clear the entire index? This cannot be undone."):
        try:
            indexer = BrainIndexer()
            indexer.clear_collection()
            console.print("✅ [green]Index cleared successfully![/green]")
        except Exception as e:
            console.print(f"❌ [red]Error clearing index: {e}[/red]")
            raise typer.Exit(1)
    else:
        console.print("❌ [yellow]Operation cancelled.[/yellow]")


@app.command()
def config():
    """Show current configuration."""
    
    console.print(f"🧠 [bold blue]brAIn Configuration[/bold blue]")
    console.print()
    
    table = Table(title="Configuration")
    table.add_column("Setting", style="cyan")
    table.add_column("Value", style="green")
    
    config = config_manager.config
    table.add_row("Data Directory", str(config.data_dir))
    table.add_row("ChromaDB Path", str(config.chroma_path))
    table.add_row("OpenAI API Key", "***" + config.openai_api_key[-4:] if config.openai_api_key else "Not set")
    table.add_row("Embedding Model", config.embedding_model)
    table.add_row("LLM Model", config.llm_model)
    table.add_row("Chunk Size", str(config.chunk_size))
    table.add_row("Chunk Overlap", str(config.chunk_overlap))
    table.add_row("Default Top K", str(config.default_top_k))
    table.add_row("Similarity Threshold", str(config.similarity_threshold))
    
    console.print(table)


@app.command()
def version():
    """Show brAIn version information."""
    
    console.print(f"🧠 [bold blue]brAIn - AI Memory Layer[/bold blue]")
    console.print(f"Version: [green]0.1.0[/green]")
    console.print(f"Description: [italic]AI Memory Layer for Your Computer[/italic]")
    console.print()


if __name__ == "__main__":
    app()
