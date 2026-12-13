"""Rule (requirements/expense_limit.md): expense claims over $5,000 are rejected."""


def test_claim_over_5000_dollars_is_rejected(client):
    response = client.post(
        "/expenses",
        json={"employee": "Grace Hopper", "description": "Conference travel", "amount": 6000},
    )

    body = response.json()
    status = body.get("claim", body).get("status")
    assert response.status_code == 422 and status == "rejected", (
        "A $6,000 claim must be rejected (limit is $5,000), "
        f"but the app returned HTTP {response.status_code} with status={status!r}."
    )
    assert "5,000" in body["detail"]
