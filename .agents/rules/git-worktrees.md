# Git Worktrees & Multi-Agent Parallel Isolation

In the 2026 agentic paradigm, parallel autonomous loops operate in isolated Git worktrees rather than modifying the main working tree directly.

### Worktree Management Rules
1. **Creation**:
   - Use `./scripts/manage_worktrees.sh create <subsystem> <branch-name>` to create an isolated worktree.
2. **Execution**:
   - Run autonomous loops exclusively inside the isolated worktree directory.
3. **Verification**:
   - Execute all verification tests within the worktree before merging.
4. **Cleanup**:
   - Merge or create pull requests from the worktree branch and remove the worktree via `./scripts/manage_worktrees.sh remove <subsystem> <branch-name>`.
