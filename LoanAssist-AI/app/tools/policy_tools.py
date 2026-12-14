from app.services.policy_service import search


def search_loan_policy(ctx, query):
    """Find fictional bank policy passages by topic or keyword."""
    return search(query)
