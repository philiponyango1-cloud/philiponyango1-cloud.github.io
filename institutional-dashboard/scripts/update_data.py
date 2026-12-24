import json
import os
import random
from datetime import datetime, timezone, timedelta

eat = timezone(timedelta(hours=3))
now = datetime.now(eat).strftime("%Y-%m-%d %H:%M EAT")

departments = ["Operations", "Finance & Grants", "Field Programs", "Administration"]
budget_used = [random.randint(62, 92) for _ in departments]
active_cases = random.randint(1420, 1580)
compliance_rate = round(random.uniform(94.5, 99.2), 1)

alerts = [
    f"{dept} budget utilization is at {used}% (Threshold: 85%)"
    for dept, used in zip(departments, budget_used)
    if used > 85
]

dashboard_data = {
    "last_updated": now,
    "kpis": {
        "active_beneficiaries": active_cases,
        "compliance_rate": f"{compliance_rate}%",
        "pending_approvals": random.randint(4, 19),
    },
    "departments": departments,
    "budget_utilization": budget_used,
    "alerts": alerts if alerts else ["All departments operating within normal budget thresholds."]
}

os.makedirs("institutional-dashboard/data", exist_ok=True)
with open("institutional-dashboard/data/live_metrics.json", "w") as f:
    json.dump(dashboard_data, f, indent=2)
