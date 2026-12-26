import { useEffect, useState } from "react";
import api from "../../services/api";
import "./TeacherAttendanceManagement.css";

interface TeacherSession {
    session_id: number;
    course_offering_id: number;
    course_code: string;
    course_name: string;
    section_name: string;
    session_date: string;
    start_time: string;
    end_time: string | null;
    status: string;
    grace_period_minutes: number;
}

interface Student {
    student_id: number;
    registration_number: string;
    full_name: string;
    email: string;
    attendance_id: number | null;
    attendance_status: string | null;
    attendance_method: string | null;
}

function TeacherAttendanceManagement() {
    const [sessions, setSessions] = useState<TeacherSession[]>([]);
    const [students, setStudents] = useState<Student[]>([]);
    const [selectedSession, setSelectedSession] = useState<number | null>(null);
    const [selectedStudent, setSelectedStudent] = useState<number | null>(null);

    const [status, setStatus] = useState("present");
    const [reasonCode, setReasonCode] = useState("FACE_RECOGNITION_FAILED");
    const [explanation, setExplanation] = useState("");

    const [loading, setLoading] = useState(false);
    const [error, setError] = useState("");
    const [message, setMessage] = useState("");

    useEffect(() => {
        loadSessions();
    }, []);

    async function loadSessions() {
        setLoading(true);
        setError("");

        try {
            const response = await api.get(
                "/api/teacher/attendance/sessions"
            );
            setSessions(response.data);
        } catch (err: any) {
            setError(
                err.response?.data?.detail ||
                "Could not load teacher sessions."
            );
        } finally {
            setLoading(false);
        }
    }

    async function loadRoster(sessionId: number) {
        setSelectedSession(sessionId);
        setSelectedStudent(null);
        setMessage("");
        setError("");

        try {
            const response = await api.get(
                `/api/teacher/attendance/sessions/${sessionId}/roster`
            );
            setStudents(response.data);
        } catch (err: any) {
            setError(
                err.response?.data?.detail ||
                "Could not load student roster."
            );
        }
    }

    async function markManualAttendance() {
        if (!selectedSession || !selectedStudent) {
            setError("Select a session and student.");
            return;
        }

        if (explanation.trim().length < 10) {
            setError("Enter an explanation of at least 10 characters.");
            return;
        }

        setLoading(true);
        setError("");
        setMessage("");

        try {
            const response = await api.post(
                `/api/teacher/attendance/sessions/${selectedSession}/students/${selectedStudent}/manual`,
                {
                    status,
                    reason_code: reasonCode,
                    explanation
                }
            );

            setMessage(response.data.message);
            setExplanation("");

            await loadRoster(selectedSession);
        } catch (err: any) {
            setError(
                err.response?.data?.detail ||
                "Manual attendance failed."
            );
        } finally {
            setLoading(false);
        }
    }

    return (
        <main className="teacher-attendance-page">
            <header className="teacher-attendance-header">
                <div>
                    <h1>Attendance Management</h1>
                    <p>Manage your assigned class sessions.</p>
                </div>
                <button onClick={loadSessions}>Refresh Sessions</button>
            </header>

            {error && <div className="teacher-attendance-error">{error}</div>}
            {message && <div className="teacher-attendance-success">{message}</div>}

            <section className="teacher-attendance-section">
                <h2>My Sessions</h2>

                {loading && <p>Loading...</p>}

                {!loading && sessions.length === 0 && (
                    <p>No assigned sessions found.</p>
                )}

                <div className="teacher-session-grid">
                    {sessions.map(session => (
                        <article
                            className="teacher-session-card"
                            key={session.session_id}
                        >
                            <h3>{session.course_name}</h3>
                            <p>{session.course_code}</p>
                            <p>Section: {session.section_name}</p>
                            <p>Session: #{session.session_id}</p>
                            <p>Date: {session.session_date}</p>
                            <p>Status: {session.status}</p>

                            <button
                                onClick={() => loadRoster(session.session_id)}
                            >
                                Manage Attendance
                            </button>
                        </article>
                    ))}
                </div>
            </section>

            {selectedSession !== null && (
                <section className="teacher-attendance-section">
                    <h2>Session #{selectedSession} Roster</h2>

                    <div className="teacher-roster-table-wrapper">
                        <table className="teacher-roster-table">
                            <thead>
                                <tr>
                                    <th>Registration</th>
                                    <th>Student</th>
                                    <th>Email</th>
                                    <th>Status</th>
                                    <th>Method</th>
                                    <th>Action</th>
                                </tr>
                            </thead>

                            <tbody>
                                {students.map(student => (
                                    <tr key={student.student_id}>
                                        <td>{student.registration_number}</td>
                                        <td>{student.full_name}</td>
                                        <td>{student.email}</td>
                                        <td>{student.attendance_status || "Not Marked"}</td>
                                        <td>{student.attendance_method || "-"}</td>
                                        <td>
                                            {!student.attendance_id ? (
                                                <button
                                                    onClick={() =>
                                                        setSelectedStudent(student.student_id)
                                                    }
                                                >
                                                    Manual Mark
                                                </button>
                                            ) : (
                                                <span>Recorded</span>
                                            )}
                                        </td>
                                    </tr>
                                ))}
                            </tbody>
                        </table>
                    </div>

                    {selectedStudent !== null && (
                        <div className="teacher-manual-form">
                            <h3>Manual Attendance</h3>

                            <label>
                                Status
                                <select
                                    value={status}
                                    onChange={e => setStatus(e.target.value)}
                                >
                                    <option value="present">Present</option>
                                    <option value="late">Late</option>
                                    <option value="absent">Absent</option>
                                    <option value="excused">Excused</option>
                                </select>
                            </label>

                            <label>
                                Reason Code
                                <select
                                    value={reasonCode}
                                    onChange={e => setReasonCode(e.target.value)}
                                >
                                    <option value="FACE_RECOGNITION_FAILED">Face Recognition Failed</option>
                                    <option value="CAMERA_FAILURE">Camera Failure</option>
                                    <option value="TECHNICAL_ISSUE">Technical Issue</option>
                                    <option value="TEACHER_CORRECTION">Teacher Correction</option>
                                    <option value="MEDICAL_EXCUSE">Medical Excuse</option>
                                    <option value="OTHER">Other</option>
                                </select>
                            </label>

                            <label>
                                Explanation
                                <textarea
                                    value={explanation}
                                    onChange={e => setExplanation(e.target.value)}
                                    placeholder="Explain why attendance is being manually marked."
                                    rows={4}
                                />
                            </label>

                            <button
                                onClick={markManualAttendance}
                                disabled={loading}
                            >
                                {loading ? "Saving..." : "Submit Manual Attendance"}
                            </button>
                        </div>
                    )}
                </section>
            )}
        </main>
    );
}

export default TeacherAttendanceManagement;