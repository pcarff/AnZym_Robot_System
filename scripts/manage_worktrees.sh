#!/usr/bin/env bash
# ==============================================================================
# Git Worktree Multi-Agent Isolation Manager
# Allows running parallel autonomous background loops without workspace clashes
# ==============================================================================
set -euo pipefail

WORKSPACE_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
WORKTREE_BASE="${WORKSPACE_ROOT}/.worktrees"
mkdir -p "${WORKTREE_BASE}"

GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

usage() {
    echo -e "${BLUE}Usage:${NC} $0 <action> [subsystem] [branch_name]"
    echo ""
    echo "Actions:"
    echo "  list                                  List all active agent worktrees across subsystems"
    echo "  create <subsystem> <branch_name>      Create an isolated worktree branch for an agent"
    echo "  remove <subsystem> <branch_name>      Remove a completed worktree"
    echo "  clean                                 Clean all pruned worktrees"
    echo ""
    echo "Subsystems:"
    echo "  anzym_gcs_ws | anzym_green | anzym_rosorin | anzym_zumo"
    echo ""
    echo "Examples:"
    echo "  $0 create anzym_gcs_ws agent-feat-webrtc"
    echo "  $0 remove anzym_gcs_ws agent-feat-webrtc"
    echo "  $0 list"
    exit 1
}

ACTION="${1:-}"

if [ -z "$ACTION" ]; then
    usage
fi

case "$ACTION" in
    list)
        echo -e "${BLUE}=== Active Git Worktrees Across Subsystems ===${NC}"
        for d in anzym_gcs_ws anzym_green anzym_rosorin anzym_zumo; do
            if [ -d "${WORKSPACE_ROOT}/$d/.git" ] || [ -f "${WORKSPACE_ROOT}/$d/.git" ]; then
                echo -e "\n${YELLOW}Subsystem: $d${NC}"
                (cd "${WORKSPACE_ROOT}/$d" && git worktree list)
            fi
        done
        ;;

    create)
        SUBSYSTEM="${2:-}"
        BRANCH="${3:-}"
        if [ -z "$SUBSYSTEM" ] || [ -z "$BRANCH" ]; then
            echo -e "${RED}Error:${NC} Missing subsystem or branch name."
            usage
        fi
        
        SUB_DIR="${WORKSPACE_ROOT}/${SUBSYSTEM}"
        if [ ! -d "$SUB_DIR" ]; then
            echo -e "${RED}Error:${NC} Subsystem directory '${SUBSYSTEM}' not found."
            exit 1
        fi

        TARGET_WORKTREE="${WORKTREE_BASE}/${SUBSYSTEM}_${BRANCH//\//_}"
        echo -e "${BLUE}Creating isolated worktree at:${NC} ${TARGET_WORKTREE}"
        
        (cd "$SUB_DIR" && git worktree add -b "$BRANCH" "$TARGET_WORKTREE")
        echo -e "${GREEN}✓ Worktree created successfully!${NC}"
        echo -e "Agent working directory: ${TARGET_WORKTREE}"
        ;;

    remove)
        SUBSYSTEM="${2:-}"
        BRANCH="${3:-}"
        if [ -z "$SUBSYSTEM" ] || [ -z "$BRANCH" ]; then
            echo -e "${RED}Error:${NC} Missing subsystem or branch name."
            usage
        fi
        
        TARGET_WORKTREE="${WORKTREE_BASE}/${SUBSYSTEM}_${BRANCH//\//_}"
        SUB_DIR="${WORKSPACE_ROOT}/${SUBSYSTEM}"

        if [ -d "$TARGET_WORKTREE" ]; then
            echo -e "${BLUE}Removing worktree:${NC} ${TARGET_WORKTREE}"
            (cd "$SUB_DIR" && git worktree remove "$TARGET_WORKTREE" --force || rm -rf "$TARGET_WORKTREE")
            (cd "$SUB_DIR" && git worktree prune)
            echo -e "${GREEN}✓ Worktree removed successfully.${NC}"
        else
            echo -e "${YELLOW}Worktree not found at ${TARGET_WORKTREE}.${NC}"
        fi
        ;;

    clean)
        echo -e "${BLUE}Pruning stale worktrees across all subsystems...${NC}"
        for d in anzym_gcs_ws anzym_green anzym_rosorin anzym_zumo; do
            if [ -d "${WORKSPACE_ROOT}/$d/.git" ] || [ -f "${WORKSPACE_ROOT}/$d/.git" ]; then
                (cd "${WORKSPACE_ROOT}/$d" && git worktree prune)
            fi
        done
        echo -e "${GREEN}✓ Clean complete.${NC}"
        ;;

    *)
        usage
        ;;
esac
