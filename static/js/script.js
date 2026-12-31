document.addEventListener("DOMContentLoaded", function() {
    const pass1 = document.getElementById("pass1");
    const pass2 = document.getElementById("pass2");
    const checkbox = document.getElementById("showPasswordCheckbox");

    if (!checkbox) return;

    checkbox.addEventListener("change", function() {
        const tipo = checkbox.checked ? "text" : "password";
        if (pass1) pass1.type = tipo;
        if (pass2) pass2.type = tipo;
    });
});