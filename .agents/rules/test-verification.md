# Autonomous Test Verification Guidelines

Before completing any task, every autonomous agent MUST verify its modifications using automated test suites:

1. **Full Workspace Check**:
   - Run `./scripts/verify_workspace.sh` from workspace root.
2. **Subsystem-Specific Verification**:
   - **GCS Backend**: `cd anzym_gcs_ws/backend && .venv/bin/pytest app/tests && .venv/bin/ruff check app`
   - **GCS Frontend**: `cd anzym_gcs_ws/frontend && npm test -- --run && npm run build`
   - **ROS Packages**: `colcon build --symlink-install` in respective robot workspace.
3. **No Regressions**:
   - Never skip or disable existing tests to make a build pass. Fix the root cause.
