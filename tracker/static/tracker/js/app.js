function getCookie(name) {
  for (const cookie of document.cookie.split(";")) {
    const item = cookie.trim();
    if (item.startsWith(`${name}=`)) return decodeURIComponent(item.substring(name.length + 1));
  }
  return null;
}

document.querySelectorAll(".complete-button").forEach((button) => {
  button.addEventListener("click", async () => {
    if (button.disabled || button.classList.contains("checked")) return;

    const card = button.closest(".habit-card");
    button.disabled = true;
    try {
      const response = await fetch(button.dataset.url, {
        method: "POST",
        headers: { "X-CSRFToken": getCookie("csrftoken"), "X-Requested-With": "XMLHttpRequest" },
      });
      const data = await response.json();
      if (!response.ok || !data.success) throw new Error("Habit completion failed");

      button.classList.add("checked");
      card.classList.add("done");
      card.querySelector(".streak-count").textContent = data.new_streak;
    } catch (error) {
      console.error(error);
      alert("Could not save this habit. Please try again.");
      button.disabled = false;
    }
  });
});
