def reconstruct_workflow(approvals):
    
    stages = ["HOD", "Finance", "Purchase"]

    results = []

    for request_id, group in approvals.groupby("request_id"):

        completed_stages = group[
            (group["status"].str.lower() == "approved")
            & (group["timestamp"].notna())
        ]["stage"].unique()

        missing_stages = [
            stage for stage in stages
            if stage not in completed_stages
        ]

        results.append({
            "request_id": request_id,
            "completed_stages": list(completed_stages),
            "missing_stages": missing_stages
        })

    return results