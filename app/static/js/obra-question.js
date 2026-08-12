(() => {
  const form = document.querySelector("#obra-question-form");
  if (!form) return;
  const input = document.querySelector("#obra-question");
  const answer = document.querySelector("#obra-answer");
  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    answer.className = "alert alert-info mt-3";
    answer.textContent = "Gemma está revisando los datos registrados…";
    try {
      const response = await fetch(form.dataset.endpoint, {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({pregunta: input.value})
      });
      const data = await response.json();
      answer.className = response.ok ? "alert alert-light border mt-3" : "alert alert-danger mt-3";
      answer.textContent = data.respuesta || data.error || "No fue posible obtener una respuesta.";
    } catch {
      answer.className = "alert alert-danger mt-3";
      answer.textContent = "No fue posible comunicarse con el servicio.";
    }
  });
})();