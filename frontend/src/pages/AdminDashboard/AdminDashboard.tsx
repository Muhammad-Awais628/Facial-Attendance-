import { useAuth } from "../../context/AuthContext";
import api from "../../services/api";
import "./AdminDashboard.css";

function AdminDashboard() {
    const { user, logout } = useAuth();

    async function handleLogout() {
        try {
            await api.post("/api/auth/logout");
        } catch {
            // Clear local session anyway.
        }
        logout();
        window.location.href = "/login";
    }

    return (
        <main className="admin-dashboard">
            <header className="admin-header">
                <div>
                    <h1>FaceAttend</h1>
                    <p>Administrator Dashboard</p>
                </div>
                <button onClick={handleLogout}>
                    Logout
                </button>
            </header>

            <section className="admin-welcome">

                <h2>Welcome, {user?.full_name}</h2>
                <p>Administrator authentication successful.</p>
                <p>Institutional Email: {user?.email}</p>
            </section>

            <section className="admin-cards">

                <article className="admin-card">
                    <h3>User Management</h3>
                    <p>Student and teacher account management will be added later.</p>
                </article>

                <article className="admin-card">
                    <h3>Academic Management</h3>
                    <p>Departments, programs, courses, and sections will appear here.</p>
                </article>

                <article className="admin-card">
                    <h3>System Reports</h3>
                    <p>Attendance and system reports will be added later.</p>
                </article>
            </section>
        </main>
    );
}

export default AdminDashboard;