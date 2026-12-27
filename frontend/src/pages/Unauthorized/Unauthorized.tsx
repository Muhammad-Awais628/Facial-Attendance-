import { Link } from "react-router-dom";
import "./Unauthorized.css";

function Unauthorized() {
    return (
        <main className="unauthorized-page">
            <div className="unauthorized-card">
                <h1>403</h1>
                <h2>Access Denied</h2>
                <p>You do not have permission to access this page.</p>
                <Link to="/login">Go to my dashboard</Link>
            </div>
        </main>
    );
}

export default Unauthorized;