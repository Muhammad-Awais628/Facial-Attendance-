import { Navigate, useNavigate } from "react-router-dom";
import LoginForm from "../../components/LoginForm/LoginForm";
import AuthLayout from "../../layouts/AuthLayout/AuthLayout";
import { useAuth, type AuthUser } from "../../context/AuthContext";
import "./Login.css";

function Login() {
    const navigate = useNavigate();
    const { user } = useAuth();

    function handleSuccess(user: AuthUser) {
        if (user.role === "student") {
            navigate("/student");
        } else if (user.role === "teacher") {
            navigate("/teacher");
        } else if (user.role === "admin") {
            navigate("/admin");
        } else {
            navigate("/unauthorized");
        }
    }

    // Signed-in users go straight to their own dashboard.
    if (user && ["student", "teacher", "admin"].includes(user.role)) {
        return <Navigate to={`/${user.role}`} replace />;
    }

    return (
        <AuthLayout>
            <div className="login-page">
                <div className="login-heading">
                    <h2>Identity access</h2>
                    <p>Sign in with your institutional account</p>
                </div>

                <LoginForm onSuccess={handleSuccess} />

                <div className="login-footer">
                    Secure university attendance portal
                </div>
            </div>
        </AuthLayout>
    );
}

export default Login;