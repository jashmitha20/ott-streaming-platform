import { useEffect, useState } from "react";
import Navbar from "../components/Navbar";
import { api } from "../api/client";
import { useAuth } from "../context/AuthContext";

export default function ProfilePage() {
  const { user } = useAuth();
  const [subscription, setSubscription] = useState({});
  const [watchHistory, setWatchHistory] = useState([]);
  const [plans, setPlans] = useState([]);
  const [planId, setPlanId] = useState("");
  const [amount, setAmount] = useState("");
  const [message, setMessage] = useState("");

  const refresh = async () => {
    const [subRes, historyRes, plansRes] = await Promise.all([
      api.get("/subscriptions/me"),
      api.get("/watch-history"),
      api.get("/subscriptions/plans")
    ]);
    setSubscription(subRes.data || {});
    setWatchHistory(historyRes.data || []);
    const availablePlans = plansRes.data || [];
    setPlans(availablePlans);
    if (availablePlans.length && !planId) {
      setPlanId(String(availablePlans[0].id));
      setAmount(String(availablePlans[0].monthly_price));
    }
  };

  useEffect(() => {
    refresh().catch(() => setMessage("Failed to load profile info"));
  }, []);

  useEffect(() => {
    const selected = plans.find((plan) => String(plan.id) === String(planId));
    if (selected) {
      setAmount(String(selected.monthly_price));
    }
  }, [planId, plans]);

  const subscribe = async () => {
    try {
      await api.post("/subscriptions/subscribe", {
        plan_id: Number(planId),
        payment_method: "card",
        amount: Number(amount)
      });
      setMessage("Subscription updated successfully.");
      await refresh();
    } catch {
      setMessage("Subscription update failed.");
    }
  };

  return (
    <div className="page">
      <Navbar />
      <main className="main-content">
        <h1>Profile</h1>
        <p>Name: {user?.name}</p>
        <p>Email: {user?.email}</p>

        <section className="profile-section">
          <h2>Current Subscription</h2>
          {subscription?.plan_name ? (
            <p>
              {subscription.plan_name} plan • ₹{subscription.monthly_price} • valid till {subscription.end_date}
            </p>
          ) : (
            <p>No active subscription yet.</p>
          )}
          <div className="subscription-form">
            <select value={planId} onChange={(e) => setPlanId(e.target.value)}>
              {plans.map((plan) => (
                <option key={plan.id} value={plan.id}>
                  {plan.name} (₹{plan.monthly_price})
                </option>
              ))}
            </select>
            <input type="number" value={amount} onChange={(e) => setAmount(e.target.value)} min="0" />
            <button className="primary-btn" onClick={subscribe}>
              Update Subscription
            </button>
          </div>
        </section>

        <section className="profile-section">
          <h2>Continue Watching</h2>
          {watchHistory.length === 0 ? (
            <p>No watch history available.</p>
          ) : (
            <ul className="history-list">
              {watchHistory.map((item) => (
                <li key={item.id}>
                  {item.title} — {Math.floor(item.progress_seconds / 60)} min watched
                </li>
              ))}
            </ul>
          )}
        </section>

        {message && <p>{message}</p>}
      </main>
    </div>
  );
}
