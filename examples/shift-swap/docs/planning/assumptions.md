# Assumptions — Shift Swap

| ID | Assumption | Basis | How to validate | Impact if wrong |
| :--- | :--- | :--- | :--- | :--- |
| ASM-001 | Every staff member has a work email already used for payroll | Owner's description of onboarding; not checked against the HR export | Scan the payroll export for blank emails before M1 ships | Those staff cannot sign in; a manager-invite path is needed, adding about two days to M2 |
| ASM-002 | Fewer than 50 staff per site, so `/open` needs no pagination | Headcount is 38 across three sites | Recheck headcount per site before v1 | The open board renders slowly; pagination moves into v1.1 |
| ASM-003 | Managers check the app at least once per shift block | Managers currently answer swap messages within about 20 minutes | Compare approval timestamps with shift start times in week one of the pilot | Median confirm time misses the 30-minute metric; auto-approve rules move into v1.1 |
