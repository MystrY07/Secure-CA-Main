const params = new URLSearchParams(window.location.search);
const name = params.get("name");
const greeting = document.getElementById("greeting");

if (name && greeting) {
    greeting.innerHTML = "Welcome, " + name + "!"; //DOM BASED XSS
}
