const expressionInput = document.getElementById("expression");
const evalButton = document.getElementById("evalButton");
const resultBox = document.getElementById("resultBox");
const historyList = document.getElementById("history");

const appendHistory = (expression, result, isError = false) => {
  const card = document.createElement("div");
  card.className = "history-item";
  card.innerHTML = `
    <strong>${expression}</strong>
    <span class="${isError ? "error" : ""}">${result}</span>
  `;
  historyList.prepend(card);
};

const evaluate = async () => {
  const expression = expressionInput.value.trim();
  if (!expression) {
    resultBox.textContent = "Please enter an expression.";
    return;
  }

  resultBox.textContent = "Calculating…";
  try {
    const response = await fetch(`/api/calc?expr=${encodeURIComponent(expression)}`);
    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.detail || "Unable to evaluate expression.");
    }

    resultBox.textContent = `Result: ${data.result}`;
    appendHistory(expression, data.result);
  } catch (error) {
    resultBox.textContent = error.message;
    resultBox.classList.add("error");
    appendHistory(expression, error.message, true);
  }
};

evalButton.addEventListener("click", evaluate);
expressionInput.addEventListener("keydown", (event) => {
  if (event.key === "Enter") {
    evaluate();
  }
});
