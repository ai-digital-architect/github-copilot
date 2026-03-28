---
name: monitoring-audit
description: >
  Audits monitoring and observability coverage including alarms,
  dashboards, SLOs, and on-call rotation. Trigger when asked to
  "audit monitoring", "check observability", or "review monitoring
  coverage".
---

## :mag: Monitoring Coverage Audit

### Assessment Criteria
- CloudWatch alarms on key metrics
- Operational dashboards (Grafana, CloudWatch)
- SLO targets defined and measurable
- On-call rotation configured
- Runbooks for common failure scenarios
- Alert routing to notification channels

### Coverage Classification
- :white_check_mark: **Fully monitored**: alarms + dashboard + SLO
- :warning: **Partially monitored**: some coverage gaps
- :x: **Unmonitored**: no monitoring configured
