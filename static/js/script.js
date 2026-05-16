// =============================================================
//  script.js  —  ROSE VITAL
//  Only handles: checkout
//  Auth + header logic is now handled by Flask session + Jinja
// =============================================================

// =============================================================
//  PROCEED TO CHECKOUT  (called from cart.html button)
// =============================================================
function proceedToCheckout() {
  const cart = JSON.parse(localStorage.getItem("cart")) || [];

  if (cart.length === 0) {
    alert("Your cart is empty.");
    return;
  }

  fetch("/checkout", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ items: cart })
  })
  .then(res => res.json())
  .then(data => {
    if (data.success) {
      // Save order to localStorage so dashboard can display it
      localStorage.setItem("lastOrder", JSON.stringify(cart));
      localStorage.removeItem("cart");
      alert("Order placed successfully!");
      window.location.href = "/customer-dashboard";
    } else if (data.error === "login_required") {
      window.location.href = "/login";
    } else if (data.error === "admin_blocked") {
      alert("Admin accounts cannot place orders.");
    } else {
      alert(data.error || "Something went wrong.");
    }
  })
  .catch(err => {
    console.error("Checkout error:", err);
    alert("Something went wrong. Please try again.");
  });
}