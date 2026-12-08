# Security policy

This repository is a defensive research prototype.

v0.1 intentionally does **not** include offensive payloads, exploit code, credential theft, persistence, remote execution, or real host/network blocking.

If you extend it, keep these boundaries:

1. Default to observe-only.
2. Require multiple independent signals before containment.
3. Keep destructive or business-impacting actions behind explicit human approval.
4. Record why every action was proposed or executed.
5. Test containment only on assets you own and control.
