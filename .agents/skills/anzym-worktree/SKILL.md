---
name: anzym-worktree
description: Create, isolate, and manage git worktrees for parallel background agent tasks across AnZym subsystems. Use when spinning up independent agent loops for feature development or bug fixes without conflicting with main branches.
---

# Git Worktree Multi-Agent Skill

## Purpose
Enables parallel agent isolation using `git worktree`. Each background agent works in a dedicated directory and branch.

## Usage

### 1. List Active Worktrees
```bash
./scripts/manage_worktrees.sh list
```

### 2. Create a New Worktree for a Subsystem
```bash
./scripts/manage_worktrees.sh create anzym_gcs_ws feat/nav-enhancement
```
This sets up an isolated directory at `../worktrees/anzym_gcs_ws_feat_nav-enhancement`.

### 3. Remove a Completed Worktree
```bash
./scripts/manage_worktrees.sh remove anzym_gcs_ws feat/nav-enhancement
```
