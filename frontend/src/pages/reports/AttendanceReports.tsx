import { useEffect, useState } from "react";
import api from "../../services/api";
import { useAuth } from "../../context/AuthContext";
import "./AttendanceReports.css";

interface AttendanceReport {
    student_id: number;
    student_name: string;
    registration_number: string;
    email: string;
    course_offering_id: number;
    course_code: string;
    course_name: string;
    section: string;
    academic_term: string;
    total_sessions: number;
    present: number;
    late: number;
    absent: number;
    excused: number;
    attendance_percentage: number;
    attendance_threshold: number;
    below_threshold: boolean;
}

function AttendanceReports() {
    const { user } = useAuth();

    const [reports, setReports] = useState<AttendanceReport[]>([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState("");

    const role = user?.role;

    const reportEndpoint =
        role === "student"
            ? "/api/student/reports/attendance"
            : role === "teacher"
                ? "/api/teacher/reports/attendance"
                : "/api/admin/reports/attendance";

    useEffect(() => {
        async function loadReports() {
            try {
                setLoading(true);
                setError("");

                const response = await api.get(reportEndpoint);

                setReports(response.data.reports || []);
            } catch (err: any) {
                setError(
                    err.response?.data?.detail ||
                    "Unable to load attendance reports."
                );
            } finally {
                setLoading(false);
            }
        }

        if (role) {
            loadReports();
        }
    }, [reportEndpoint, role]);

    async function downloadReport(fileType: "excel" | "pdf") {
        try {
            const response = await api.get(
                `${reportEndpoint}/export/${fileType}`,
                {
                    responseType: "blob",
                }
            );

            const blob = new Blob([response.data], {
                type: fileType === "pdf"
                    ? "application/pdf"
                    : "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            });

            const url = window.URL.createObjectURL(blob);
            const link = document.createElement("a");

            link.href = url;
            link.download = `attendance_report.${fileType === "excel" ? "xlsx" : "pdf"}`;

            document.body.appendChild(link);
            link.click();
            link.remove();

            window.URL.revokeObjectURL(url);
        } catch {
            setError("Unable to download the report.");
        }
    }

    if (loading) {
        return <div className="attendance-reports">Loading reports...</div>;
    }

    return (
        <main className="attendance-reports">
            <header className="reports-header">
                <div>
                    <h1>Attendance Reports</h1>
                    <p>View and export attendance records.</p>
                </div>

                <div className="reports-actions">
                    <button onClick={() => downloadReport("excel")}>
                        Export Excel
                    </button>

                    <button onClick={() => downloadReport("pdf")}>
                        Export PDF
                    </button>
                </div>
            </header>

            {error && <p className="reports-error">{error}</p>}

            <section className="reports-summary">
                <article>
                    <span>Total Records</span>
                    <strong>{reports.length}</strong>
                </article>

                <article>
                    <span>Below Threshold</span>
                    <strong>
                        {reports.filter(r => r.below_threshold).length}
                    </strong>
                </article>

                <article>
                    <span>Satisfactory</span>
                    <strong>
                        {reports.filter(r => !r.below_threshold).length}
                    </strong>
                </article>
            </section>

            <div className="reports-table-wrapper">
                <table className="reports-table">
                    <thead>
                        <tr>
                            {role !== "student" && <th>Student</th>}
                            {role !== "student" && <th>Registration</th>}
                            <th>Course</th>
                            <th>Section</th>
                            <th>Sessions</th>
                            <th>Present</th>
                            <th>Late</th>
                            <th>Absent</th>
                            <th>Excused</th>
                            <th>Attendance</th>
                            <th>Threshold</th>
                            <th>Result</th>
                        </tr>
                    </thead>

                    <tbody>
                        {reports.map(report => (
                            <tr
                                key={`${report.student_id}-${report.course_offering_id}`}
                            >
                                {role !== "student" && (
                                    <td>{report.student_name}</td>
                                )}

                                {role !== "student" && (
                                    <td>{report.registration_number}</td>
                                )}

                                <td>
                                    <strong>{report.course_code}</strong>
                                    <small>{report.course_name}</small>
                                </td>

                                <td>{report.section}</td>
                                <td>{report.total_sessions}</td>
                                <td>{report.present}</td>
                                <td>{report.late}</td>
                                <td>{report.absent}</td>
                                <td>{report.excused}</td>

                                <td>
                                    {report.attendance_percentage.toFixed(2)}%
                                </td>

                                <td>
                                    {report.attendance_threshold.toFixed(2)}%
                                </td>

                                <td>
                                    <span
                                        className={
                                            report.below_threshold
                                                ? "report-status below"
                                                : "report-status satisfactory"
                                        }
                                    >
                                        {report.below_threshold
                                            ? "Below Threshold"
                                            : "Satisfactory"}
                                    </span>
                                </td>
                            </tr>
                        ))}

                        {reports.length === 0 && (
                            <tr>
                                <td
                                    colSpan={role === "student" ? 10 : 12}
                                    className="reports-empty"
                                >
                                    No attendance reports are available.
                                </td>
                            </tr>
                        )}
                    </tbody>
                </table>
            </div>
        </main>
    );
}

export default AttendanceReports;