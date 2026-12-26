import { useAuth } from "../../context/AuthContext";
import api from "../../services/api";
import "./TeacherDashboard.css";

function TeacherDashboard() {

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
        <main className="teacher-dashboard">
            <header className="teacher-header">

                <div>
                    <h1>FaceAttend</h1>
                    <p>Teacher Dashboard</p>
                </div>

                <button onClick={handleLogout}>Logout</button>
            </header>

            <section className="teacher-welcome">
                <h2>Welcome, {user?.full_name}</h2>
                <p>Teacher authentication successful.</p>
                <p>Institutional Email: {user?.email}</p>
            </section>

            <section className="teacher-cards">
                <article className="teacher-card">
                    <h3>My Classes</h3>
                    <p>Assigned courses will appear here.</p>
                </article>

                <article className="teacher-card">
                    <h3>Attendance Management</h3>

                    <p>
                        View assigned class sessions, student rosters,
                        and manually mark attendance when face verification fails.
                    </p>

                    <a href="/teacher/attendance">
                        Manage Attendance
                    </a>
                </article>

                <article className="teacher-card">
                    <h3>Attendance Reports</h3>
                    <p>Student attendance reports will appear here.</p>
                </article>
            </section>
        </main>
    );
}

export default TeacherDashboard;
