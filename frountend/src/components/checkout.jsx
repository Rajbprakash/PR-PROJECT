import React, { useState } from "react";

const API = "http://127.0.0.1:8000/api";

function Checkout({ cart }) {

  const [name, setName] = useState("");
  const [mobile, setMobile] = useState("");
  const [address, setAddress] = useState("");
  const [consent, setConsent] = useState(false);
  const [loading, setLoading] = useState(false);

  const total = cart.reduce(
    (sum, item) =>
      sum + Number(item.price) * item.quantity,
    0
  );

  const payNow = async () => {

    if (!name || !mobile || !address) {
      alert("Please enter all customer details");
      return;
    }

    if (!/^[6-9]\d{9}$/.test(mobile)) {
      alert("Enter a valid Indian mobile number");
      return;
    }

    if (cart.length === 0) {
      alert("Your cart is empty");
      return;
    }

    setLoading(true);

    try {

      // Load Razorpay Checkout
      if (!window.Razorpay) {

        await new Promise((resolve, reject) => {

          const script = document.createElement("script");

          script.src =
            "https://checkout.razorpay.com/v1/checkout.js";

          script.onload = resolve;
          script.onerror = reject;

          document.body.appendChild(script);
        });
      }

      // Create backend order
      const response = await fetch(
        `${API}/shop/checkout/`,
        {
          method: "POST",

          headers: {
            "Content-Type": "application/json"
          },

          body: JSON.stringify({
            customer_name: name,
            mobile_number: "91" + mobile,
            address: address,
            whatsapp_consent: consent,

            items: cart.map(item => ({
              product_id: item.id,
              quantity: item.quantity
            }))
          })
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.error || "Order creation failed"
        );
      }

      const options = {

        key: data.razorpay_key,

        amount: data.amount,

        currency: data.currency,

        name: "PR PROJECT",

        description: "Product Purchase",

        order_id: data.razorpay_order_id,

        handler: async function (payment) {

          try {

            const verifyResponse = await fetch(
              `${API}/shop/verify-payment/`,
              {
                method: "POST",

                headers: {
                  "Content-Type": "application/json"
                },

                body: JSON.stringify({
                  order_id: data.order_id,
                  razorpay_payment_id:
                    payment.razorpay_payment_id,
                  razorpay_signature:
                    payment.razorpay_signature
                })
              }
            );

            const result = await verifyResponse.json();

            if (!verifyResponse.ok) {
              throw new Error(
                result.error || "Verification failed"
              );
            }

            alert(
              "Payment Verified Successfully! Order ID: " +
              data.order_id
            );

            window.location.reload();

          } catch (error) {

            alert(error.message);
          }
        },

        prefill: {
          name: name,
          contact: mobile
        },

        theme: {
          color: "#183153"
        }
      };

      const razorpay = new window.Razorpay(options);

      razorpay.on("payment.failed", function () {
        alert("Payment failed. Please try again.");
      });

      razorpay.open();

    } catch (error) {

      alert(error.message);

    } finally {

      setLoading(false);
    }
  };

  return (

    <div className="container mt-4">

      <div className="card shadow p-4">

        <h3>PR PROJECT Checkout</h3>

        <hr />

        <input
          className="form-control mb-3"
          placeholder="Customer Name"
          value={name}
          onChange={e => setName(e.target.value)}
        />

        <input
          className="form-control mb-3"
          placeholder="10 Digit Mobile Number"
          value={mobile}
          onChange={e => setMobile(e.target.value)}
        />

        <textarea
          className="form-control mb-3"
          placeholder="Delivery Address"
          value={address}
          onChange={e => setAddress(e.target.value)}
        />

        <div className="form-check mb-3">

          <input
            type="checkbox"
            className="form-check-input"
            checked={consent}
            onChange={e => setConsent(e.target.checked)}
            id="whatsappConsent"
          />

          <label
            className="form-check-label"
            htmlFor="whatsappConsent"
          >
            I agree to receive my order bill
            through WhatsApp.
          </label>

        </div>

        <h4>
          Total: ₹{total.toFixed(2)}
        </h4>

        <button
          className="btn btn-primary w-100 mt-3"
          onClick={payNow}
          disabled={loading || cart.length === 0}
        >
          {loading ? "Processing..." : "Pay Now"}
        </button>

      </div>

    </div>
  );
}

export default Checkout;