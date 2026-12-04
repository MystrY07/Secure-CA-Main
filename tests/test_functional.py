def test_home_page(client):
    response = client.get("/")  # tests endpoint '/'

    assert response.status_code == 200
    assert b"To-Do Application" in response.data
