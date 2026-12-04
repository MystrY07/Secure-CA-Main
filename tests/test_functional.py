# reusable auth helper function to avoid repeated reg when testing
def register_and_login(client):
    client.post("/register", data={
        "username": "testuser",
        "password": "TestPassword123!"
    })

    client.post("/login", data={
        "username": "testuser",
        "password": "TestPassword123!"
    })


# test home page
def test_home_page(client):
    response = client.get("/")  # tests endpoint '/'

    assert response.status_code == 200
    assert b"To-Do Application" in response.data


# test user reg; verifies that users can register, and will be redirected to home page
def test_registration(client):
    response = client.post("/register", data={
        "username": "testuser",
        "password": "TestPassword123!"
    }, follow_redirects=True)

    assert response.status_code == 200
    assert response.request.path == "/login"


# test duplicate reg; verifies that two accounts cant have same username
def test_duplicate_registration(client):
    client.post("/register", data={
        "username": "testuser",
        "password": "TestPassword123!"
    })

    response = client.post("/register", data={
        "username": "testuser",
        "password": "AnotherPassword123!"
    })

    assert b"Username already exists." in response.data


# test empty reg fields; verifies server-side input validation
def test_empty_registration(client):
    response = client.post("/register", data={
        "username": "",
        "password": ""
    })

    assert b"All fields are required." in response.data


# test successful login; checking both login dedirection and if users details have been stored in session
def test_successful_login(client):
    client.post("/register", data={
        "username": "testuser",
        "password": "TestPassword123!"
    })

    response = client.post("/login", data={
        "username": "testuser",
        "password": "TestPassword123!"
    }, follow_redirects=True)

    assert response.status_code == 200
    assert response.request.path == "/dashboard"

    with client.session_transaction() as session:
        assert "user_id" in session
        assert session["username"] == "testuser"


# test incorrect password rejection, also indirectly verifies that bcrypt is functioning
def test_incorrect_password(client):
    client.post("/register", data={
        "username": "testuser",
        "password": "TestPassword123!"
    })

    response = client.post("/login", data={
        "username": "testuser",
        "password": "WrongPassword"
    })

    assert b"Invalid username or password." in response.data

    with client.session_transaction() as session:
        assert "user_id" not in session


# test nonexistent user login; verifies that user does not exist + prevention of enumeration through auth error message
def test_nonexistent_user(client):
    response = client.post("/login", data={
        "username": "nonexistent",
        "password": "TestPassword123!"
    })

    assert b"Invalid username or password." in response.data

    with client.session_transaction() as session:
        assert "user_id" not in session


# test logout
def test_logout(client):
    client.post("/register", data={
        "username": "testuser",
        "password": "TestPassword123!"
    })

    client.post("/login", data={
        "username": "testuser",
        "password": "TestPassword123!"
    })

    response = client.post("/logout", follow_redirects=True)

    assert response.request.path == "/login"

    with client.session_transaction() as session:
        assert "user_id" not in session
        assert "username" not in session


# test task creation
def test_create_task(client):
    register_and_login(client)

    response = client.post("/tasks/create", data={
        "title": "Complete SAP assignment"
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b"Complete SAP assignment" in response.data


# test task rejection
def test_empty_task(client):
    register_and_login(client)

    response = client.post("/tasks/create", data={
        "title": "   "
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b"No tasks found." in response.data


# test task completion
def test_complete_task(client):
    register_and_login(client)

    client.post("/tasks/create", data={
        "title": "Complete SAP assignment"
    })

    response = client.post(
        "/tasks/complete/1",
        follow_redirects=True
    )

    assert response.status_code == 200
    assert b"Complete SAP assignment" in response.data
    assert b"Completed" in response.data


# test task deletion
def test_delete_task(client):
    register_and_login(client)

    client.post("/tasks/create", data={
        "title": "Complete SAP assignment"
    })

    response = client.post(
        "/tasks/delete/1",
        follow_redirects=True
    )

    assert response.status_code == 200
    assert b"Complete SAP assignment" not in response.data
    assert b"No tasks found." in response.data


# test task searching
def test_search_tasks(client):
    register_and_login(client)

    client.post("/tasks/create", data={
        "title": "Complete SAP assignment"
    })

    client.post("/tasks/create", data={
        "title": "Study for exam"
    })

    response = client.get("/dashboard", query_string={
        "search": "SAP"
    })

    assert response.status_code == 200
    assert b"Complete SAP assignment" in response.data
    assert b"Study for exam" not in response.data


# test task no w/ matching result
def test_search_no_results(client):
    register_and_login(client)

    client.post("/tasks/create", data={
        "title": "Complete SAP assignment"
    })

    response = client.get("/dashboard", query_string={
        "search": "nonexistent"
    })

    assert response.status_code == 200
    assert b"No tasks found." in response.data
    assert b"Complete SAP assignment" not in response.data
