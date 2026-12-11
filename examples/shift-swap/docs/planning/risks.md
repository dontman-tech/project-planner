# Risk Register — Shift Swap

Score is likelihood × impact (1 low, 2 medium, 3 high → 1–9). Anything scoring 6 or more needs a mitigation and a named owner before v1 starts.

| ID | Risk | Likelihood | Impact | Score | Mitigation | Trigger / early warning | Owner |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| RISK-001 | Two staff claim the same shift in the same second, leaving an ambiguous assignment | medium | high | 6 | Unique constraint on `Shift.claimed_by` plus a 409 response that names the winner | Any 409 spike above 10 per day, or two assignees in the audit log | Dana Ruiz |
| RISK-002 | Manager approval becomes the new bottleneck, so swaps take longer than the group chat | medium | high | 6 | One-tap approval on mobile, email digest of pending swaps, and a dashboard badge | Median offer-to-confirm above 30 minutes for two consecutive weeks | Dana Ruiz |
| RISK-003 | Some staff have no work email, so they cannot sign in | low | high | 3 | Check the payroll export before M1 ships; add a manager-invite path if any are missing | Blank email found in the export | Priya Shah |
| RISK-004 | Postmark delivery delays hide decision emails during the pilot | medium | medium | 4 | In-app status is authoritative; queue and retry for 30 minutes; delivery failures shown on `/admin/swaps` | Delivery failure rate above 2% in a day | Priya Shah |
