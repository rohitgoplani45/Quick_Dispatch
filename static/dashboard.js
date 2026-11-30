const form = document.querySelector("#order-form");
const message = document.querySelector("#message");
const activeOrders = document.querySelector("#active-orders");
const stats = document.querySelector("#stats");

async function api(url, options = {}) {
  const response = await fetch(url, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  const body = await response.json();
  if (!response.ok) {
    throw new Error(body.error || "Request failed.");
  }
  return body;
}

async function refreshStats() {
  try {
    stats.textContent = JSON.stringify(await api("/api/stats"), null, 2);
  } catch (error) {
    message.textContent = error.message;
  }
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const data = new FormData(form);

  const payload = {
    order_id: data.get("order_id"),
    items: data.get("items"),
    location: [Number(data.get("x")), Number(data.get("y"))],
    priority: Number(data.get("priority") || 0),
  };
  const deadline = data.get("deadline");
  if (deadline !== "") payload.deadline_minutes = Number(deadline);

  try {
    const result = await api("/api/orders", {
      method: "POST",
      body: JSON.stringify(payload),
    });
    message.textContent = result.message;
    form.reset();
    await refreshStats();
  } catch (error) {
    message.textContent = error.message;
  }
});

document.querySelector("#dispatch-button").addEventListener("click", async () => {
  try {
    const result = await api("/api/dispatch", { method: "POST" });
    message.textContent = result.message;

    const row = document.createElement("div");
    row.className = "active-order";
    const label = document.createElement("span");
    label.textContent = `Order ${result.order.order_id} — ${result.partner}`;
    const button = document.createElement("button");
    button.textContent = "Complete";
    button.addEventListener("click", async () => {
      try {
        const completed = await api(
          `/api/orders/${encodeURIComponent(result.order.order_id)}/complete`,
          { method: "POST" },
        );
        row.remove();
        message.textContent = completed.message;
        await refreshStats();
      } catch (error) {
        message.textContent = error.message;
      }
    });

    row.append(label, button);
    activeOrders.append(row);
    await refreshStats();
  } catch (error) {
    message.textContent = error.message;
  }
});

document.querySelector("#refresh-button").addEventListener("click", refreshStats);
refreshStats();
