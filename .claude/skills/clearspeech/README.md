# ClearSpeech Skill for Claude

A skill for Claude Code that helps people with aphasia or other communication difficulties express themselves clearly.

Before Claude does anything, it rewrites unclear messages into a clear sentence and asks for confirmation. Only after confirmation does it act.

Works in English, French, and German.

## Install

```bash
mkdir -p ~/.claude/skills
cp -R claude-clearspeech-skill ~/.claude/skills/clearspeech
```

Restart Claude Code after installing.

## Uninstall

```bash
rm -rf ~/.claude/skills/clearspeech
```

Restart Claude Code after uninstalling.
