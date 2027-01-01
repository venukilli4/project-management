USER = {"username": "asha", "email": "asha@example.com", "password": "secret123"}


# A helper, not a test: its name does not start with test_
def login(client, name):
    data = {"username": name, "email": f"{name}@example.com", "password": "secret123"}
    client.post("/auth/register", json=data)
    token = client.post("/auth/login", json=data).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}  # proves who is asking


def test_projects_require_login(client):
    assert client.get("/project/").status_code == 401


def test_register(client):
    response = client.post("/auth/register", json=USER)
    assert response.status_code == 201
    assert "password" not in response.json()


def test_duplicate_email_is_rejected(client):
    client.post("/auth/register", json=USER)
    assert client.post("/auth/register", json=USER).status_code == 409


def test_wrong_password_cannot_log_in(client):
    client.post("/auth/register", json=USER)
    wrong = {**USER, "password": "wrong-password"}
    assert client.post("/auth/login", json=wrong).status_code == 401


def test_other_user_cannot_delete_project(client):
    owner = login(client, "owner")
    other = login(client, "other")
    project = client.post("/project/", json={"name": "Website"}, headers=owner).json()

    response = client.delete(f"/project/{project['id']}", headers=other)
    assert response.status_code == 403


def test_assignee_can_change_status_but_not_delete(client):
    owner = login(client, "owner")    # first user, id 1
    member = login(client, "member")  # second user, id 2
    client.post("/project/", json={"name": "Website"}, headers=owner)
    client.post("/tasks/", json={"title": "Design", "project_id": 1}, headers=owner)
    client.post("/project/1/members", json={"email": "member@example.com"}, headers=owner)
    client.patch("/tasks/assign", json={"task_id": 1, "user_id": 2}, headers=owner)

    status = client.patch("/tasks/1/status", json={"status": "completed"}, headers=member)
    assert status.status_code == 200
    assert client.delete("/tasks/1", headers=member).status_code == 403


def test_deleting_project_deletes_its_tasks(client):
    owner = login(client, "owner")
    client.post("/project/", json={"name": "Website"}, headers=owner)
    client.post("/tasks/", json={"title": "Design", "project_id": 1}, headers=owner)

    assert client.delete("/project/1", headers=owner).status_code == 200
    assert client.get("/tasks/1", headers=owner).status_code == 404