import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { api } from "../api/client";
import { useAuth } from "../context/AuthContext";

export default function AuthPage() {
  const navigate = useNavigate();
  const { login } = useAuth();
  const [isRegister, setIsRegister] = useState(false);
  const [formData, setFormData] = useState({ name: "", email: "", password: "", confirmPassword: "" });
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");

  const onChange = (e) => setFormData((prev) => ({ ...prev, [e.target.name]: e.target.value }));

  const onSubmit = async (e) => {
    e.preventDefault();
    setError("");
    if (isRegister && formData.password !== formData.confirmPassword) {
      setError("Password and confirm password do not match.");
      return;
    }
    setSubmitting(true);
    try {
      const endpoint = isRegister ? "/auth/register" : "/auth/login";
      const payload = isRegister
        ? { name: formData.name.trim(), email: formData.email.trim().toLowerCase(), password: formData.password }
        : { email: formData.email.trim().toLowerCase(), password: formData.password };
      const { data } = await api.post(endpoint, payload);
      login(data.user, data.access_token);
      navigate("/");
    } catch (err) {
      setError(err.response?.data?.detail || "Authentication failed");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="auth-page">
      <div className="auth-card">
        <h1>{isRegister ? "Create Account" : "Sign In"}</h1>
        <form onSubmit={onSubmit}>
          {isRegister && <input name="name" placeholder="Name" value={formData.name} onChange={onChange} required />}
          <input name="email" type="email" placeholder="Email" value={formData.email} onChange={onChange} required />
          <input
            name="password"
            type="password"
            placeholder="Password"
            value={formData.password}
            onChange={onChange}
            required
          />
          {isRegister && (
            <input
              name="confirmPassword"
              type="password"
              placeholder="Confirm Password"
              value={formData.confirmPassword}
              onChange={onChange}
              required
            />
          )}
          {error && <p className="error-text">{error}</p>}
          <button type="submit" disabled={submitting}>
            {submitting ? "Please wait..." : isRegister ? "Register" : "Login"}
          </button>
        </form>
        <p>
          {isRegister ? "Already have an account?" : "New user?"}{" "}
          <button className="link-btn" onClick={() => setIsRegister((v) => !v)}>
            {isRegister ? "Login" : "Register"}
          </button>
        </p>
      </div>
    </div>
  );
}
