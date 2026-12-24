import { useNavigate } from "react-router-dom";
import LoginForm from "../../components/LoginForm/LoginForm";
import AuthLayout from "../../layouts/AuthLayout/AuthLayout";
import type { AuthUser } from "../../context/AuthContext";
import "./Login.css";

function Login() {
    const navigate = useNavigate();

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

    return (
        <AuthLayout>
            <div className="login-page">
                <div className="login-heading">
                    <h2>Welcome Back</h2>
                    <p>Sign in with your institutional account</p>
                </div>

                <LoginForm onSuccess={handleSuccess}/>

                <div className="login-footer">
                    Secure university attendance portal
                </div>
            </div>
        </AuthLayout>
    );
}

export default Login;