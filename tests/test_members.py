from test_api import login

def test_members(client):
    o,m,x=login(client,"owner"),login(client,"member"),login(client,"other")
    client.post("/project/",json={"name":"p"},headers=o)
    url="/project/1/members"; body={"email":"member@example.com"}
    assert client.post(url,json=body,headers=x).status_code==403
    assert client.post(url,json=body,headers=o).status_code==201
    assert client.post(url,json=body,headers=o).status_code==409
    assert client.get("/project/1",headers=m).status_code==200
    assert len(client.get("/project/",headers=m).json())==1
    assert client.get(url,headers=m).json()[0]["id"]==2
    assert client.delete("/project/1",headers=m).status_code==403
    assert client.delete(url+"/2",headers=o).status_code==200
    assert client.get("/project/1",headers=m).status_code==403
    client.post(url,json=body,headers=o)
    assert client.delete("/project/1",headers=o).status_code==200


def test_cannot_assign_task_to_non_member(client):
    owner = login(client, "owner")
    login(client, "outsider")  # user id 2, not in the project
    client.post("/project/", json={"name": "p"}, headers=owner)
    client.post("/tasks/", json={"title": "t", "project_id": 1}, headers=owner)

    response = client.patch("/tasks/assign", json={"task_id": 1, "user_id": 2}, headers=owner)
    assert response.status_code == 400