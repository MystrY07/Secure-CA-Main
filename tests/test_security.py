import bcrypt
from database import get_db_connection


# auth helper
def register_and_login(client, username="testuser"):
    client.post("/register", data={
        "username": username,
        "password": "TestPassword123!"
    })

    client.post("/login", data={
        "username": username,
        "password": "TestPassword123!"
    })


# test apostrophe handling
def test_sql_apostrophe(client):
    register_and_login(client)

    response = client.get("/dashboard", query_string={
        "search": "'"
    })

    assert response.status_code == 200


# test legit input containing apostrophes
def test_sql_legitimate_apostrophe(client):
    register_and_login(client)

    client.post("/tasks/create", data={
        "title": "Bob's assignment"
    })

    response = client.get("/dashboard", query_string={
        "search": "Bob's assignment"
    })

    assert response.status_code == 200
    assert b"<td>Bob&#39;s assignment</td>" in response.data


# test SQL injection mitigation
def test_sql_injection_search(client):
    register_and_login(client)

    client.post("/tasks/create", data={
        "title": "Private assignment"
    })

    response = client.get("/dashboard", query_string={
        "search": "' OR '1'='1' -- "
    })

    assert response.status_code == 200
    assert b"Private assignment" not in response.data
    assert b"No tasks found." in response.data


# test SQL injection and user data isolation
def test_sql_injection_data_isolation(client):
    register_and_login(client, "user1")

    client.post("/tasks/create", data={
        "title": "Confidential user1 task"
    })

    client.post("/logout")

    register_and_login(client, "user2")

    client.post("/tasks/create", data={
        "title": "User2 assignment"
    })

    response = client.get("/dashboard", query_string={
        "search": "' OR '1'='1' -- "
    })

    assert response.status_code == 200
    assert b"Confidential user1 task" not in response.data
    assert b"User2 assignment" not in response.data
    assert b"No tasks found." in response.data


# password hashing test; verifies user exits and has valid bcrypt hashed password
def test_password_hashing(client):
    password = "TestPassword123!"

    client.post("/register", data={
        "username": "hashuser",
        "password": password
    })

    conn = get_db_connection()

    user = conn.execute(
        "SELECT password FROM users WHERE username = ?",
        ("hashuser",)
    ).fetchone()

    conn.close()

    assert user is not None
    assert user["password"] != password
    assert bcrypt.checkpw(
        password.encode("utf-8"),
        user["password"].encode("utf-8")
    )


# stored XSS test
def test_stored_xss(client):
    register_and_login(client)

    payload = "<script>alert('XSS')</script>"

    client.post("/tasks/create", data={
        "title": payload
    })

    response = client.get("/dashboard")

    assert response.status_code == 200
    assert payload.encode() not in response.data
    assert b"&lt;script&gt;" in response.data


# reflected XSS test
def test_reflected_xss(client):
    register_and_login(client)

    payload = "<script>alert('XSS')</script>"

    response = client.get("/dashboard", query_string={
        "search": payload
    })

    assert response.status_code == 200
    assert payload.encode() not in response.data
    assert b"&lt;script&gt;" in response.data
