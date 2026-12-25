# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with
code in this repository.

## Language

**IMPORTANT: Always respond in Korean (한국어) when working with this codebase,
as this is a Korean personal blog.**

## Project Overview

This is a Korean personal blog powered by Pelican (static site generator) with a
custom CLI tool for content management. The blog uses a custom "clean" theme and
supports both Markdown and reStructuredText content.

## Common Commands

### Blog Management

- `uv run cli post <TITLE>` - Create a new blog post with proper metadata
  template
- `uv run cli preview` - Start development server with auto-reload (
  `pelican --autoreload --listen`)
- `uv run cli build` - Build site for production using publishconf.py
- `uv run cli clean` - Clean output directory and cache files

### Package Management

- `uv sync` - Install dependencies from uv.lock
- `uv add <package>` - Add new dependency

### Git Submodules

- `git submodule update --init --recursive` - Initialize and update all submodules
- `git submodule update --remote` - Update submodules to latest remote version

**Note**: The `clean` theme is managed as a Git submodule from a separate repository (`git@github.com:ujuc/clean.git`). When cloning this repository, make sure to initialize submodules to get the theme files.

**Theme upgrade order**: commit and push the `clean` submodule first, then bump
the parent pointer in one commit together with the settings coupled to that
theme change. Never change the article `<title>` format
(`{SITENAME}/{title}`) or the giscus `data-mapping`: giscus matches existing
Discussions by page title, so a change detaches every existing comment thread.

## Architecture

### Content Structure

- Blog posts are stored in `content/blog/YYYY/` directories
- Posts use Pelican metadata format with Title, Date, Category, Tags, Slug,
  Summary
- Images are organized in `content/img/YYYY/` matching post dates
- Content supports both Markdown (.md) and reStructuredText (.rst)

### CLI Tool (`cli/main.py`)

- Built with Cleo framework for command-line interface
- PostCmd: Generates post templates with Korean slug support
- PreviewCmd: Wrapper for Pelican development server
- BuildCmd: Production build using publishconf.py settings
- CleanCmd: Cleanup utility for output and cache directories

### Configuration

- `pelicanconf.py`: Development configuration with relative URLs
- `publishconf.py`: Production configuration with absolute URLs, analytics, and
  feeds
- Uses custom "clean" theme located in `clean/` directory
- Markdown extensions include md-pele (`md_pele`), toc, codehilite, and more

### Key Features

- Korean language support with proper timezone (Asia/Seoul)
- Mermaid diagrams drawn in the browser by Pele (md-pele)
- Giscus comments (`data-mapping="title"`)
- Year/month/day archive pages
- `sitemap.xml` via pelican-sitemap (robots.txt `Sitemap:` line via pelican-seo)
- Google Analytics and AdSense integration in production
