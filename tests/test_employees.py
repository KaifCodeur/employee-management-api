VALID = {
    "name": "Kaif",
    "email": "kaif@test.com",
    "department": "IT",
    "salary": 50000,
    "status": "Active",
}


def make(client, **overrides):
    return client.post("/employees", json={**VALID, **overrides})


def test_create_employee(client):
    r = make(client)
    assert r.status_code == 201
    body = r.json()
    assert body["id"] == 1
    assert body["email"] == "kaif@test.com"


def test_duplicate_email_returns_409(client):
    make(client)
    r = make(client)
    assert r.status_code == 409


def test_negative_salary_returns_422(client):
    assert make(client, salary=-5).status_code == 422


def test_invalid_email_returns_422(client):
    assert make(client, email="not-an-email").status_code == 422


def test_invalid_status_returns_422(client):
    assert make(client, status="Actve").status_code == 422


def test_get_missing_employee_returns_404(client):
    assert client.get("/employees/999").status_code == 404


def test_get_employee_by_id(client):
    make(client)
    r = client.get("/employees/1")
    assert r.status_code == 200
    assert r.json()["name"] == "Kaif"


def test_update_status_to_inactive(client):
    make(client)
    r = client.patch("/employees/1", json={"status": "Inactive"})
    assert r.status_code == 200
    assert r.json()["status"] == "Inactive"


def test_update_with_null_returns_422(client):
    make(client)
    r = client.patch("/employees/1", json={"salary": None})
    assert r.status_code == 422


def test_update_to_existing_email_returns_409(client):
    make(client)
    make(client, email="other@test.com")
    r = client.patch("/employees/2", json={"email": "kaif@test.com"})
    assert r.status_code == 409


def test_filter_by_department_and_pagination(client):
    make(client, email="a@test.com", department="IT")
    make(client, email="b@test.com", department="IT")
    make(client, email="c@test.com", department="HR")

    r = client.get("/employees?department=IT")
    assert r.status_code == 200
    assert len(r.json()) == 2

    r = client.get("/employees?limit=1&skip=1")
    assert len(r.json()) == 1
    assert r.json()[0]["email"] == "b@test.com"


def test_delete_then_get_returns_404(client):
    make(client)
    assert client.delete("/employees/1").status_code == 204
    assert client.get("/employees/1").status_code == 404
    
def test_search_by_name(client):
    make(client, name="Kaif Shaik", email="a@test.com")
    make(client, name="Ravi Kumar", email="b@test.com")
    r = client.get("/employees?name=kaif")
    assert r.status_code == 200
    assert [e["name"] for e in r.json()] == ["Kaif Shaik"]


def test_sort_by_salary_desc(client):
    make(client, email="a@test.com", salary=30000)
    make(client, email="b@test.com", salary=90000)
    make(client, email="c@test.com", salary=60000)
    r = client.get("/employees?sort_by=salary&order=desc")
    assert [e["salary"] for e in r.json()] == [90000, 60000, 30000]


def test_invalid_sort_field_returns_422(client):
    assert client.get("/employees?sort_by=password").status_code == 422