#!/usr/bin/env bash
# ==============================================================================
# AnZym Ecosystem Unified Verification Suite
# Autonomous Agentic Loop Verifier (2026)
# ==============================================================================
set -euo pipefail

WORKSPACE_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

PASSED_STEPS=0
FAILED_STEPS=0

log_header() {
    echo -e "\n${BLUE}================================================================${NC}"
    echo -e "${BLUE}  $1${NC}"
    echo -e "${BLUE}================================================================${NC}"
}

report_pass() {
    echo -e "${GREEN}✓ PASS:${NC} $1"
    PASSED_STEPS=$((PASSED_STEPS + 1))
}

report_fail() {
    echo -e "${RED}✗ FAIL:${NC} $1"
    FAILED_STEPS=$((FAILED_STEPS + 1))
}

log_header "1. Ground Control Station — Backend Tests (Pytest)"
if (cd "${WORKSPACE_ROOT}/anzym_gcs_ws/backend" && .venv/bin/pytest app/tests); then
    report_pass "Backend Pytest test suite passed"
else
    report_fail "Backend Pytest test suite failed"
fi

log_header "2. Ground Control Station — Frontend Tests (Vitest)"
if (cd "${WORKSPACE_ROOT}/anzym_gcs_ws/frontend" && npm test -- --run); then
    report_pass "Frontend Vitest test suite passed"
else
    report_fail "Frontend Vitest test suite failed"
fi

log_header "3. Ground Control Station — Frontend Build (TypeScript & Vite)"
if (cd "${WORKSPACE_ROOT}/anzym_gcs_ws/frontend" && npm run build); then
    report_pass "Frontend TypeScript compilation & Vite bundle passed"
else
    report_fail "Frontend build failed"
fi

log_header "4. Platform Template Engine Validation"
if python3 -c '
import yaml, os, glob
template_dir = "'"${WORKSPACE_ROOT}"'/anzym_gcs_ws/backend/templates"
files = glob.glob(os.path.join(template_dir, "**/*.yaml"), recursive=True)
assert len(files) > 0, "No template YAML files found!"
for f in files:
    with open(f, "r") as fp:
        data = yaml.safe_load(fp)
        assert isinstance(data, dict), f"Failed to load dict from {f}"
print(f"Successfully validated {len(files)} platform templates.")
'; then
    report_pass "Platform YAML templates are valid"
else
    report_fail "Platform template validation failed"
fi

log_header "5. ROS Subsystems Manifest Validation"
ROS_PKGS_VALID=true
for d in "${WORKSPACE_ROOT}/anzym_green" "${WORKSPACE_ROOT}/anzym_rosorin" "${WORKSPACE_ROOT}/anzym_zumo"; do
    if [ -d "$d" ]; then
        if [ -f "$d/README.md" ]; then
            echo -e "  Found valid subsystem: $(basename "$d")"
        else
            echo -e "  Missing README in $(basename "$d")"
            ROS_PKGS_VALID=false
        fi
    fi
done

if [ "$ROS_PKGS_VALID" = true ]; then
    report_pass "All ROS subsystem workspaces verified"
else
    report_fail "Some ROS subsystem workspaces have invalid structure"
fi

# ==============================================================================
# Summary
# ==============================================================================
log_header "Verification Summary"
echo -e "  ${GREEN}Passed Steps: ${PASSED_STEPS}${NC}"
echo -e "  ${RED}Failed Steps: ${FAILED_STEPS}${NC}"

if [ "$FAILED_STEPS" -eq 0 ]; then
    echo -e "\n${GREEN}★★★ ALL SYSTEM CHECKS PASSED — READY FOR PRODUCTION / DEPLOYMENT ★★★${NC}\n"
    exit 0
else
    echo -e "\n${RED}⚠ VERIFICATION FAILED WITH ${FAILED_STEPS} ERRORS — PLEASE RESOLVE BEFORE MERGING ⚠${NC}\n"
    exit 1
fi
