# 🧠 brAIn - AI Memory Layer

**brAIn** is a local-first AI memory layer that gives your computer persistent, searchable context. It lets you ask your computer anything you've done — and it actually answers.

## 🎯 What is brAIn?

brAIn is **NOT** a productivity app or task manager. It's a **memory substrate** — a developer-grade system that captures, embeds, and recalls context from your local environment.

### Core Philosophy
> brAIn lets users ask their computer anything they've done — and it actually answers.

## ✨ Features

### 🧩 Intelligent Indexing
- **Smart File Processing**: Automatically scans and indexes `.py`, `.md`, `.txt`, `.json`, `.csv`, `.yaml`, `.yml` files
- **Intelligent Chunking**: Breaks down large files into semantic chunks with overlap
- **Clean Text Extraction**: Removes comments, docstrings, and formatting noise
- **Local Embeddings**: Uses OpenAI's `text-embedding-3-large` for high-quality semantic understanding

### 🔍 Semantic Recall
- **Natural Language Queries**: Ask questions in plain English
- **Contextual Answers**: AI-generated responses with source citations
- **Similarity Search**: Find relevant content even with different wording
- **Source Attribution**: See exactly which files and chunks contain the information

### 🛠️ Developer-Centric UX
- **Clean CLI**: Powered by `typer` + `rich` with beautiful terminal output
- **Local-First**: All data stays on your machine (except API calls)
- **Configurable**: Customizable chunk sizes, similarity thresholds, and more
- **Extensible**: Modular architecture for future integrations

## 🚀 Quick Start

### Installation

```bash
# Clone the repository
git clone <repository-url>
cd brAIn_app

# Install dependencies
pip3 install -r requirements.txt

# Install brAIn globally
pip3 install -e .
```

### Configuration

Set your OpenAI API key:

```bash
export OPENAI_API_KEY="your-api-key-here"
```

### Basic Usage

```bash
# Index files in a directory
brain index ~/my-project

# Ask questions about your files
brain ask "How does the authentication system work?"

# Check statistics
brain stats

# View configuration
brain config
```

## 📖 Commands

### `brain index <path>`
Index files in a directory for semantic search.

**Options:**
- `--recursive/--no-recursive`: Index subdirectories (default: true)
- `--force`: Force reindexing of all files
- `--verbose, -v`: Show detailed output

**Example:**
```bash
brain index ~/projects/my-app --recursive
```

### `brain ask "<query>"`
Ask a question about your indexed files.

**Options:**
- `--top-k, -k`: Number of relevant chunks to use (default: 5)
- `--verbose, -v`: Show detailed sources

**Examples:**
```bash
brain ask What database configuration is used?
brain ask How does the User class work? --top-k 3
brain ask "What security issues are mentioned?"  # Quotes still work
```

### `brain stats`
Show statistics about your indexed data.

### `brain clear`
Clear the entire index (with confirmation).

### `brain config`
Show current configuration.

### `brain version`
Show brAIn version information.

## 🏗️ Architecture

```
brAIn/
├── client/
│   ├── cli.py          # CLI commands (index, ask, stats, etc.)
│   ├── indexer.py      # File scanning + embeddings
│   ├── retriever.py    # Semantic search + context assembly
│   ├── config.py       # Configuration management
│   └── utils/          # Text processing utilities
├── examples/           # Sample files for testing
├── data/              # Local ChromaDB storage
└── README.md
```

### Data Flow

1. **Index**: Files → Text Extraction → Chunking → Embeddings → ChromaDB
2. **Query**: Question → Embedding → Similarity Search → Context Assembly → AI Answer

## ⚙️ Configuration

brAIn stores configuration in `~/.brain/config.json`:

```json
{
  "data_dir": "/Users/username/.brain",
  "chroma_path": "/Users/username/.brain/chroma",
  "embedding_model": "text-embedding-3-large",
  "llm_model": "gpt-4o",
  "chunk_size": 1000,
  "chunk_overlap": 200,
  "default_top_k": 5,
  "similarity_threshold": -0.5
}
```

### Environment Variables

- `OPENAI_API_KEY`: Your OpenAI API key (required)
- `BRAIN_EMBEDDING_MODEL`: Override embedding model
- `BRAIN_LLM_MODEL`: Override LLM model

## 🔧 Advanced Usage

### Custom File Types

brAIn supports many file types out of the box. To add support for new types, modify the `supported_extensions` in `config.py`.

### Ignoring Files

Create a `.brainignore` file in any directory to skip files:

```
node_modules/
*.log
.env
```

### Chunking Strategy

- **Chunk Size**: 1000 characters (configurable)
- **Overlap**: 200 characters (configurable)
- **Smart Boundaries**: Breaks at word boundaries when possible

## 🧪 Example Workflow

```bash
# 1. Index your project
brain index ~/my-project

# 2. Ask about specific functionality
brain ask How does the rate limiting work?

# 3. Get implementation details
brain ask What are the database schema changes needed?

# 4. Find security considerations
brain ask What security issues are mentioned in the code?

# 5. Check your memory stats
brain stats
```

## 🔒 Privacy & Security

- **Local-First**: All file content stays on your machine
- **API Calls Only**: Only embeddings and LLM calls go to OpenAI
- **No Telemetry**: ChromaDB runs locally with telemetry disabled
- **Configurable**: You control what gets indexed and how

## 🚧 Future Roadmap

- **Real-time Indexing**: Watch files for changes and auto-update
- **Cross-App Capture**: Terminal history, clipboard, browser tabs
- **REST API**: HTTP interface for other tools to query your memory
- **GUI Interface**: Visual timeline and file exploration
- **Local LLMs**: Support for running models locally

## 🤝 Contributing

brAIn is designed to be a developer-grade tool. Contributions are welcome!

### Development Setup

```bash
# Install in development mode
pip3 install -e .

# Run tests
python3 -m pytest

# Format code
black client/
```

## 📄 License

MIT License - see LICENSE file for details.

---

**brAIn** - Your computer's memory, made searchable. 🧠