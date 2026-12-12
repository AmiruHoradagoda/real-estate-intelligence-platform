# Real Estate Intelligence Platform

An AI engineering project focused on context engineering, advanced retrieval-augmented generation, and AI system performance evaluation using real estate information from the Prime Lands website.

Developed as part of the AI Engineer Essentials — Context Engineering Mini Project 02.

## Project Objectives

*   Asynchronous property data ingestion using Playwright.
*   Comparison of five document chunking strategies.
*   Persistent vector indexing using Qdrant.
*   Retrieval-Augmented Generation (RAG).
*   Two-tier semantic caching (CAG).
*   Corrective Retrieval-Augmented Generation (CRAG).
*   Retrieval quality, latency, and cost evaluation.

## Technology Stack

*   Python 3.11
*   uv
*   Playwright
*   BeautifulSoup
*   Pydantic
*   PyYAML
*   Pytest
*   Jupyter Notebook
*   Ruff

## Getting Started

### Prerequisites

*   Python 3.11
*   uv
*   Git

### Installation

```
uv sync
uv run playwright install chromium
```

### Validate the Environment

```
uv run python scripts/smoke_test.py
```

### Run Tests

```
uv run pytest -v
```

### Code Quality

```
uv run ruff check src tests scripts
uv run ruff format --check src tests scripts
```

## Configuration

Application settings are managed through `config.yaml`. Environment-specific secrets must be stored in `.env` and must not be committed to version control.

## Development Status

*   Project initialization
*   Configuration management
*   Configuration validation
*   Logging and exception handling
*   Foundation validation
*   Property crawling
*   Chunking and vector indexing
*   RAG, CAG and CRAG services
*   Performance evaluation
*   Engineering report
*   Portfolio enhancements

## Disclaimer

This is an independent educational project. It is not an official product of, or affiliated with, Prime Lands. Data collection must respect applicable website policies and access restrictions.