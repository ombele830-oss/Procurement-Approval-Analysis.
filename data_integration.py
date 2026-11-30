import pandas as pd

def integrate_data(requests, approvals, purchase_orders, receipts):

    # Combine purchase request information
    data = requests.merge(
        approvals,
        on="request_id",
        how="left"
    )

    # Add purchase order information
    data = data.merge(
        purchase_orders,
        on="request_id",
        how="left"
    )

    # Add receipt and invoice information
    data = data.merge(
        receipts,
        on="request_id",
        how="left"
    )

    return data