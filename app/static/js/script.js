
document.addEventListener("DOMContentLoaded", () => {

    const newsText = document.getElementById("newsText");
    const checkButton = document.getElementById("checkButton");
    const loading = document.getElementById("loading");
    const result = document.getElementById("result");
    const charCount = document.getElementById("charCount");

    // Character Counter
    newsText.addEventListener("input", () => {
        charCount.textContent =
            `${newsText.value.length} characters`;
    });

    // Analyze News
    checkButton.addEventListener("click", async () => {

        const text = newsText.value.trim();

        result.classList.add("hidden");

        if (text.length < 20) {
            alert("Please enter at least 20 characters.");
            return;
        }

        loading.classList.remove("hidden");
        checkButton.disabled = true;

        try {

            const response = await fetch("/predict", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({ text })
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(
                    data.detail?.[0]?.msg || "Prediction failed"
                );
            }

            // Prediction
            const predictionElement =
                document.getElementById("prediction");

            predictionElement.textContent = data.prediction;

            predictionElement.classList.remove("fake", "real");

            if (data.prediction.toUpperCase() === "FAKE") {
                predictionElement.classList.add("fake");
            } else if (data.prediction.toUpperCase() === "REAL") {
                predictionElement.classList.add("real");
            }

            // Confidence
            const confidence = Number(data.confidence);

            if (!Number.isFinite(confidence)) {
                throw new Error("Invalid confidence value received.");
            }

            document.getElementById("confidence").textContent =
                `${confidence}%`;

            const confidenceBar =
                document.getElementById("confidenceBar");

            confidenceBar.style.width =
                `${Math.min(100, Math.max(0, confidence))}%`;

            // Explanation
            document.getElementById("explanation").textContent =
                data.explanation;

            // Influential Tokens
            const tokensContainer =
                document.getElementById("tokens");

            tokensContainer.replaceChildren();

            data.influential_tokens.forEach(token => {
                const tag = document.createElement("span");

                tag.className = "token-tag";
                tag.textContent = token;

                tokensContainer.appendChild(tag);
            });

            // Explainability Method
            document.getElementById("method").textContent =
                data.explainability_method;

            // Show Results
            result.classList.remove("hidden");

            // Animate Confidence Bar
            requestAnimationFrame(() => {
                confidenceBar.style.width =
                    `${Math.min(100, Math.max(0, confidence))}%`;
            });

        } catch (error) {

            console.error("Prediction Error:", error);
            alert(error.message);

        } finally {

            loading.classList.add("hidden");
            checkButton.disabled = false;

        }
    });

});
