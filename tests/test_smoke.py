def test_small_claim_is_approved(client):
    response = client.post(
        "/expenses",
        json={"employee": "Ada Lovelace", "description": "Team lunch", "amount": 100},
    )

    assert response.status_code == 201, response.text
    claim = response.json()
    assert claim["status"] == "approved"
    assert claim["amount_cents"] == 10_000
