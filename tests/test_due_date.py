from test_api import login

def test_task_due_date(client):
    owner = login(client, "owner")
    client.post("/project/", json={"name": "p"}, headers=owner)
    task = {"title": "t", "project_id": 1, "due_date": "2027-02-15"}
    client.post("/tasks/", json=task, headers=owner)
    assert client.get("/tasks/1", headers=owner).json()["due_date"] == "2027-02-15"

    bad = {**task, "due_date": "tomorrow"}
    assert client.post("/tasks/", json=bad, headers=owner).status_code == 422