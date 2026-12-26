import { useAuth } from "../../context/AuthContext";

import api from "../../services/api";
import { Link } from "react-router-dom";
import "./StudentDashboard.css";

function StudentDashboard() {
    const { user, logout } = useAuth();

    async function handleLogout() {
        try {
            await api.post("/api/auth/logout");
        } catch {
            // Local logout will still proceed.
        }
        logout();
        window.location.href = "/login";
    }

    return (
        <main className="student-dashboard">
            <header className="student-header">
                <div>
                    <h1>FaceAttend</h1>
                    <p>Student Dashboard</p>
                </div>
                <button onClick={handleLogout}>
                    Logout
                </button>
            </header>

            <section className="student-welcome">
                <h2>Welcome, {user?.full_name}</h2>
                <p>You are authenticated as a student.</p>
                <p>Institutional Email: {user?.email}</p>
            </section>

            <section className="student-cards">
                <article className="student-card">
                    <h3>My Attendance</h3>
                    <p>Attendance records will be available in a later phase.</p>
                </article>

                <article className="student-card">
                    <h3>My Courses</h3>
                    <p>Your enrolled courses will be displayed here.</p>
                </article>

                <article className="student-card">
                    <h3>Face Verification</h3>
                    <Link to="/student/face-registration">
                        Live Face Enrollment
                    </Link>
                </article>
                <article className="student-card">
                    <h3>Face Verification</h3>
                    <p>Verify your identity using your registered face
                    during an active attendance session.
                    </p>

                    <Link to="/student/face-verification">
                        Start Face Verification
                    </Link>
                </article>
            </section>
        </main>
    );
}

export default StudentDashboard;