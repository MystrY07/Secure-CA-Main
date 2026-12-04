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
