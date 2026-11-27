---
name: decibel-tools-guide
description: Use when discovering or learning what Decibel MCP tools are available — lists all 20 domains and how to use them
---

# Decibel Tools Guide

This plugin connects Claude Code to the Decibel MCP server, giving you access to 26 facade tools across 20 domains.

## Available Tools

| Domain | Tool | What it does |
|--------|------|-------------|
| Work tracking | `sentinel` | Issues, epics, ADRs, project health |
| Architecture | `architect` | ADRs, system design decisions |
| Intelligence | `oracle` | Portfolio summaries, project context |
| Design | `designer` | Design critiques, token audits, lateral sessions |
| Learning | `learnings` | Record and retrieve project learnings |
| Context | `context` | Project context packs, scoped knowledge |
| Git forensics | `git` | Commit analysis, blame, change patterns |
| Coordination | `coordinator` | Multi-agent messaging, task delegation |
| Experiments | `dojo` | Experiment tracking, A/B tests, graduated rollouts |
| Feedback | `feedback` | User feedback collection and analysis |
| Forecasting | `forecast` | Project timeline and effort estimates |
| Friction | `friction` | Developer experience friction logging |
| Corpus | `corpus` | Document indexing and search |
| Roadmap | `roadmap` | Project roadmap management |
| Registry | `registry` | Project registry, aliases, metadata |
| Guardian | `guardian` | Security policy and compliance checks |
| Studio | `studio` | Creative pipeline tools |
| Terminal | `terminal` | Trading terminal operations |
| Voice | `voice` | Brand voice and tone management |
| Workflow | `workflow` | Process automation and triggers |

## Tool Priority

When working in a Decibel project, always check if a Decibel MCP tool covers the task before falling back to skills or built-in plugins. The MCP tools have project-specific context and coordination capabilities that generic tools lack.

## Getting Help

Run any tool with no arguments to see its usage. Tool descriptions include common patterns and pitfalls. For example, `sentinel` with no arguments will print its available actions and required parameters.

Tools accept a `projectId` parameter to target a specific project. If omitted, they default to the current working directory's project.
