import { useState } from "react";

import {
    useAuth,
    type AuthUser
} from "../../context/AuthContext";

import "./LoginForm.css";

interface LoginFormProps {
    onSuccess: (user: AuthUser) => void;
}

function LoginForm({
    onSuccess
}: LoginFormProps) {

    const { login } = useAuth();
    const [email, setEmail] = useState("");
    const [password, setPassword] = useState("");
    const [error, setError] = useState("");
    const [submitting, setSubmitting] = useState(false);

    async function handleSubmit(
        event: React.FormEvent<HTMLFormElement>
    ) {
        event.preventDefault();
        setError("");
        setSubmitting(true);

        try {
            const authenticatedUser = await login(
                email.trim().toLowerCase(),
                password
            );
            onSuccess(authenticatedUser);

        } catch (err: any) {
            setError(
                err.response?.data?.detail ||
                "Login failed. Please check your email and password."
            );

        } finally {
            setSubmitting(false);
        }
    }

    return (
        <form
            className="login-form"
            onSubmit={handleSubmit}
        >
            <div className="login-field">

                <label htmlFor="email">
                    Institutional Email
                </label>
                <input
                    id="email"
                    type="email"
                    value={email}
                    onChange={(event) =>
                        setEmail(event.target.value)
                    }
                    placeholder="name@ucp.edu.pk"
                    required
                    autoComplete="username"
                />
            </div>

            <div className="login-field">
                <label htmlFor="password">
                    Password
                </label>
                <input
                    id="password"
                    type="password"
                    value={password}
                    onChange={(event) =>
                        setPassword(event.target.value)
                    }
                    placeholder="Enter your password"
                    required
                    autoComplete="current-password"
                />
            </div>

            {error && (
                <div className="login-error">
                    {error}
                </div>
            )}
            <button
                type="submit"
                className="login-button"
                disabled={submitting}
            >
                {submitting ? "Signing in..." : "Sign In"}
            </button>
        </form>
    );
}

export default LoginForm;