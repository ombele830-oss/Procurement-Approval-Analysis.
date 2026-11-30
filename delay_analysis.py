import pandas as pd

def calculate_delay(requests, approvals):

    results = []

    for request_id in requests["request_id"]:

        records = approvals[
            approvals["request_id"] == request_id
        ].copy()

        records["timestamp"] = pd.to_datetime(
            records["timestamp"],
            errors="coerce"
        )

        approved = records[
            records["status"].str.lower() == "approved"
        ]

        approved = approved.dropna(
            subset=["timestamp"]
        )

        approved = approved.sort_values("timestamp")

        total_days = None

        if len(approved) >= 2:
            total_days = (
                approved["timestamp"].max()
                - approved["timestamp"].min()
            ).days

        results.append({
            "request_id": request_id,
            "approval_duration_days": total_days
        })

    return pd.DataFrame(results)