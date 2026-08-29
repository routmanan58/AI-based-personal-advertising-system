// LOGIN VALIDATION
function validateLogin() {

    let username = document.getElementById("username").value;
    let password = document.getElementById("password").value;

    if(username == "" || password == ""){

        alert("Please enter User ID and Password");
        return false;

    }

    if(password.length < 4){

        alert("Password must be at least 4 characters");
        return false;

    }

    return true;
}


// REGISTER VALIDATION
function validateRegister(){

    let name = document.getElementById("name").value;
    let interest = document.getElementById("interest").value;

    if(name == "" || interest == ""){

        alert("Please fill all fields");
        return false;

    }

    alert("Registration Successful!");

    return true;
}


// WELCOME MESSAGE
function welcomeMessage(){

    alert("Welcome to AI Based Personal Advertising System");

}