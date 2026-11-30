import plotly.express as px

def create_department_chart(data):

    chart = px.bar(
        data,
        x="department",
        y="approval_duration_days",
        title="Department Wise Approval Delay",
        color="department"
    )

    return chart
