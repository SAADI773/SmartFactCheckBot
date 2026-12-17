
document.addEventListener("DOMContentLoaded", () => {

    // ==========================================
    // 1. ELEMENTS
    // ==========================================

    const $ = (id) => document.getElementById(id);

    // Loader
    const starterLoader = $("starterLoader");

    // Theme
    const themeToggle = $("themeToggle");
    const themeIcon = $("themeIcon");
    const modeButton = $("modeButton");
    const modeMenu = $("modeMenu");

    // Authentication
    const authModal = $("authModal");
    const authBackdrop = $("authBackdrop");
    const authClose = $("authClose");

    const loginOpen = $("loginOpen");
    const registerOpen = $("registerOpen");

    const loginPanel = $("loginPanel");
    const registerPanel = $("registerPanel");

    const loginForm = $("loginForm");
    const registerForm = $("registerForm");

    const loginEmail = $("loginEmail");
    const loginPassword = $("loginPassword");

    const registerName = $("registerName");
    const registerEmail = $("registerEmail");
    const registerPassword = $("registerPassword");

    const showRegister = $("showRegister");
    const showLogin = $("showLogin");
    const authMessage = $("authMessage");

    // News Analyzer
    const newsText = $("newsText");
    const charCount = $("charCount");
    const checkButton = $("checkButton");
    const loading = $("loading");
    const result = $("result");

    const prediction = $("prediction");
    const confidence = $("confidence");
    const confidenceBar = $("confidenceBar");
    const explanation = $("explanation");
    const tokens = $("tokens");
    const method = $("method");


    // ==========================================
    // 2. STARTER LOADER
    // ==========================================

    window.addEventListener("load", () => {
        setTimeout(() => {
            starterLoader?.classList.add("hide");
        }, 700);
    });


    // ==========================================
    // 3. THEME MANAGEMENT
    // ==========================================

    const systemPreference = window.matchMedia(
        "(prefers-color-scheme: light)"
    );

    let savedTheme = localStorage.getItem("sfb-theme") || "dark";

    function applyTheme(theme) {

        savedTheme = theme;

        const actualTheme = theme === "system"
            ? (systemPreference.matches ? "light" : "dark")
            : theme;

        document.documentElement.setAttribute(
            "data-theme",
            actualTheme
        );

        if (themeIcon) {
            themeIcon.textContent =
                actualTheme === "dark" ? "☀️" : "🌙";
        }

        localStorage.setItem("sfb-theme", theme);
    }

    applyTheme(savedTheme);

    themeToggle?.addEventListener("click", () => {

        const currentTheme =
            document.documentElement.getAttribute("data-theme");

        applyTheme(
            currentTheme === "dark" ? "light" : "dark"
        );
    });

    modeButton?.addEventListener("click", (event) => {
        event.stopPropagation();
        modeMenu?.classList.toggle("hidden");
    });

    document.querySelectorAll("[data-theme-choice]").forEach(button => {

        button.addEventListener("click", () => {

            const selectedTheme =
                button.getAttribute("data-theme-choice");

            applyTheme(selectedTheme);
            modeMenu?.classList.add("hidden");
        });
    });

    document.addEventListener("click", (event) => {

        if (
            modeMenu &&
            modeButton &&
            !modeMenu.contains(event.target) &&
            !modeButton.contains(event.target)
        ) {
            modeMenu.classList.add("hidden");
        }
    });

    systemPreference.addEventListener("change", () => {

        if (savedTheme === "system") {
            applyTheme("system");
        }
    });


    // ==========================================
    // 4. AUTHENTICATION MODAL
    // ==========================================

    function showAuthMessage(message, type = "error") {

        if (!authMessage) return;

        authMessage.textContent = message;
        authMessage.className = `auth-message ${type}`;
        authMessage.classList.remove("hidden");
    }

    function clearAuthMessage() {

        if (!authMessage) return;

        authMessage.textContent = "";
        authMessage.className = "auth-message hidden";
    }

    function openAuth(panel = "login") {

        if (!authModal) return;

        authModal.classList.remove("hidden");
        clearAuthMessage();

        if (panel === "register") {
            loginPanel?.classList.add("hidden");
            registerPanel?.classList.remove("hidden");
        } else {
            registerPanel?.classList.add("hidden");
            loginPanel?.classList.remove("hidden");
        }
    }

    function closeAuth() {
        authModal?.classList.add("hidden");
        clearAuthMessage();
    }

    loginOpen?.addEventListener("click", () => {
        openAuth("login");
    });

    registerOpen?.addEventListener("click", () => {
        openAuth("register");
    });

    showRegister?.addEventListener("click", (event) => {
        event.preventDefault();
        openAuth("register");
    });

    showLogin?.addEventListener("click", (event) => {
        event.preventDefault();
        openAuth("login");
    });

    authClose?.addEventListener("click", closeAuth);
    authBackdrop?.addEventListener("click", closeAuth);

    document.addEventListener("keydown", (event) => {

        if (event.key === "Escape") {
            closeAuth();
        }
    });


    // ==========================================
    // 5. AUTHENTICATION API
    // ==========================================

    async function authRequest(endpoint, data = null) {

        const options = {
            method: data ? "POST" : "GET",
            credentials: "same-origin",
            headers: {}
        };

        if (data) {
            options.headers["Content-Type"] = "application/json";
            options.body = JSON.stringify(data);
        }

        const response = await fetch(endpoint, options);

        const responseData = await response.json();

        if (!response.ok) {

            throw new Error(
                responseData.detail ||
                "Authentication request failed."
            );
        }

        return responseData;
    }


    // ==========================================
    // 6. USER LOGIN STATE
    // ==========================================

    let logoutButton = null;

    const originalLoginText =
        loginOpen?.textContent || "Login";

    const originalRegisterText =
        registerOpen?.textContent || "Register";

    function updateUserInterface(user) {

        if (user) {

            if (loginOpen) {
                loginOpen.textContent = user.username;
                loginOpen.disabled = true;
            }

            if (registerOpen) {
                registerOpen.classList.add("hidden");
            }

            if (!logoutButton && loginOpen) {

                logoutButton = document.createElement("button");

                logoutButton.type = "button";
                logoutButton.textContent = "Logout";
                logoutButton.className = loginOpen.className;

                loginOpen.insertAdjacentElement(
                    "afterend",
                    logoutButton
                );

                logoutButton.addEventListener(
                    "click",
                    handleLogout
                );
            }

            if (logoutButton) {
                logoutButton.classList.remove("hidden");
            }

        } else {

            if (loginOpen) {
                loginOpen.textContent = originalLoginText;
                loginOpen.disabled = false;
            }

            if (registerOpen) {
                registerOpen.textContent = originalRegisterText;
                registerOpen.classList.remove("hidden");
            }

            logoutButton?.classList.add("hidden");
        }
    }


    // ==========================================
    // 7. REGISTRATION
    // ==========================================

    registerForm?.addEventListener("submit", async (event) => {

        event.preventDefault();

        const username = registerName.value.trim();
        const email = registerEmail.value.trim();
        const password = registerPassword.value;

        if (username.length < 3) {
            showAuthMessage(
                "Username must contain at least 3 characters."
            );
            return;
        }

        if (password.length < 8) {
            showAuthMessage(
                "Password must contain at least 8 characters."
            );
            return;
        }

        const submitButton = registerForm.querySelector(
            'button[type="submit"]'
        );

        if (submitButton) {
            submitButton.disabled = true;
            submitButton.textContent = "Creating account...";
        }

        try {

            const data = await authRequest(
                "/auth/register",
                {
                    username,
                    email,
                    password
                }
            );

            updateUserInterface(data);
            registerForm.reset();

            closeAuth();

            alert(
                `Welcome ${data.username}! Your account has been created successfully.`
            );

        } catch (error) {

            showAuthMessage(error.message, "error");

        } finally {

            if (submitButton) {
                submitButton.disabled = false;
                submitButton.textContent = "Create Account";
            }
        }
    });


    // ==========================================
    // 8. LOGIN
    // ==========================================

    loginForm?.addEventListener("submit", async (event) => {

        event.preventDefault();

        const email = loginEmail.value.trim();
        const password = loginPassword.value;

        const submitButton = loginForm.querySelector(
            'button[type="submit"]'
        );

        if (submitButton) {
            submitButton.disabled = true;
            submitButton.textContent = "Signing in...";
        }

        try {

            const data = await authRequest(
                "/auth/login",
                {
                    email,
                    password
                }
            );

            updateUserInterface(data);
            loginForm.reset();

            closeAuth();

            alert(
                `Welcome back, ${data.username}!`
            );

        } catch (error) {

            showAuthMessage(error.message, "error");

        } finally {

            if (submitButton) {
                submitButton.disabled = false;
                submitButton.textContent = "Login";
            }
        }
    });


    // ==========================================
    // 9. LOGOUT
    // ==========================================

    async function handleLogout() {

        if (!confirm("Are you sure you want to logout?")) {
            return;
        }

        try {

            await authRequest("/auth/logout", {});

            updateUserInterface(null);

            alert("You have been logged out successfully.");

        } catch (error) {

            alert(error.message);
        }
    }


    // ==========================================
    // 10. CHECK EXISTING LOGIN SESSION
    // ==========================================

    async function checkLoginSession() {

        try {

            const user = await authRequest("/auth/me");

            updateUserInterface(user);

        } catch (error) {

            updateUserInterface(null);
        }
    }

    checkLoginSession();


    // ==========================================
    // 11. NEWS CHARACTER COUNTER
    // ==========================================

    newsText?.addEventListener("input", () => {

        if (charCount) {

            charCount.textContent =
                newsText.value.length;
        }
    });


    // ==========================================
    // 12. NEWS PREDICTION API
    // ==========================================

    checkButton?.addEventListener("click", async () => {

        const text = newsText.value.trim();

        if (text.length < 20) {

            alert(
                "Please enter at least 20 characters of news."
            );

            return;
        }

        checkButton.disabled = true;

        loading?.classList.remove("hidden");
        result?.classList.add("hidden");

        try {

            const response = await fetch("/predict", {

                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({
                    text: text
                })
            });

            const data = await response.json();

            if (!response.ok) {

                throw new Error(
                    data.detail || "Prediction failed."
                );
            }

            prediction.textContent = data.prediction;

            confidence.textContent =
                `${Number(data.confidence).toFixed(2)}%`;

            confidenceBar.style.width =
                `${Math.min(100, Math.max(0, Number(data.confidence)))}%`;

            explanation.textContent =
                data.explanation;

            method.textContent =
                data.explainability_method || "N/A";

            tokens.innerHTML = "";

            const influentialTokens =
                data.influential_tokens || [];

            if (influentialTokens.length > 0) {

                influentialTokens.forEach(token => {

                    const span = document.createElement("span");

                    span.className = "token";
                    span.textContent = token;

                    tokens.appendChild(span);
                });

            } else {

                tokens.textContent =
                    "No influential tokens found.";
            }

            result?.classList.remove("hidden");

        } catch (error) {

            alert(error.message);

        } finally {

            loading?.classList.add("hidden");
            checkButton.disabled = false;
        }
    });

});
