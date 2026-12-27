import { useState } from "react";

import { useAuth, type AuthUser } from "../../context/AuthContext";

import "./LoginForm.css";

interface LoginFormProps {
  onSuccess: (user: AuthUser) => void;
}

const roles = [
  { name: "Student", placeholder: "l1f23bscs0000@ucp.edu.pk" },
  { name: "Teacher", placeholder: "firstname.lastname@ucp.edu.pk" },
  { name: "Admin", placeholder: "name@ucp.edu.pk" },
];

function LoginForm({ onSuccess }: LoginFormProps) {
  const { login } = useAuth();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  // Visual only: the server decides the role from the account.
  const [role, setRole] = useState(roles[0]);
  const [showPassword, setShowPassword] = useState(false);

  async function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    setSubmitting(true);

    try {
      const authenticatedUser = await login(
        email.trim().toLowerCase(),
        password,
        role.name.toLowerCase(),
      );
      onSuccess(authenticatedUser);
    } catch (err: any) {
      setError(
        err.response?.data?.detail ||
          "Login failed. Please check your email and password.",
      );
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <form className="login-form" onSubmit={handleSubmit}>
      <div className="login-roles" role="group" aria-label="I am signing in as">
        {roles.map((item) => (
          <button
            key={item.name}
            type="button"
            aria-pressed={item === role}
            onClick={() => setRole(item)}
          >
            {item.name}
          </button>
        ))}
      </div>

      <div className="login-field">
        <label htmlFor="email">Institutional Email</label>
        <input
          id="email"
          type="email"
          value={email}
          onChange={(event) => setEmail(event.target.value)}
          placeholder={role.placeholder}
          required
          autoComplete="username"
        />
      </div>

      <div className="login-field">
        <div className="login-label-row">
          <label htmlFor="password">Password</label>
          <button type="button" onClick={() => setShowPassword(!showPassword)}>
            {showPassword ? "Hide" : "Show"}
          </button>
        </div>
        <input
          id="password"
          type={showPassword ? "text" : "password"}
          value={password}
          onChange={(event) => setPassword(event.target.value)}
          placeholder="Enter your password"
          required
          autoComplete="current-password"
        />
      </div>

      {error && (
        <div className="login-error" role="alert">
          {error}
        </div>
      )}
      <button type="submit" className="login-button" disabled={submitting}>
        {submitting ? "Signing in..." : "Sign In"}
      </button>
    </form>
  );
}

export default LoginForm;
