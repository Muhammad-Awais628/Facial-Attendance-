import {
    useEffect,
    useState
} from "react";

import studentAttendanceService from "../../services/studentAttendanceService";

import type {
    AttendanceRecord,
    AttendanceSummary
} from "../../types/studentAttendance";

import "./StudentAttendance.css";


function StudentAttendance() {

    const [summary, setSummary] =
        useState<AttendanceSummary[]>([]);

    const [records, setRecords] =
        useState<AttendanceRecord[]>([]);

    const [loading, setLoading] =
        useState(true);

    const [error, setError] =
        useState("");


    useEffect(() => {
        loadAttendance();
    }, []);


    async function loadAttendance() {
        setLoading(true);
        setError("");

        try {
            const summaryData =
                await studentAttendanceService.getAttendanceSummary();

            const recordData =
                await studentAttendanceService.getAttendanceRecords();

            setSummary(summaryData);
            setRecords(recordData);

        } catch (error: any) {
            setError(
                error.response?.data?.detail ||
                "Unable to load attendance data."
            );
        } finally {
            setLoading(false);
        }
    }


    function getStatusClass(status: string) {
        if (status === "present") {
            return "attendance-status-present";
        }

        if (status === "late") {
            return "attendance-status-late";
        }

        if (status === "absent") {
            return "attendance-status-absent";
        }

        return "attendance-status-excused";
    }


    if (loading) {
        return (
            <main className="student-attendance-page">
                <div className="attendance-loading">
                    Loading attendance...
                </div>
            </main>
        );
    }


    return (
        <main className="student-attendance-page">

            <header className="attendance-page-header">
                <div>
                    <h1>My Attendance</h1>
                    <p>
                        View your course attendance and attendance history.
                    </p>
                </div>

                <button
                    type="button"
                    onClick={loadAttendance}
                >
                    Refresh
                </button>
            </header>
            <p>Totals and percentages include a lecture after it ends.</p>

            {error && (
                <div className="attendance-error">
                    {error}
                </div>
            )}


            <section className="attendance-summary-section">

                <h2>Course Attendance Summary</h2>

                {summary.length === 0 && (
                    <p>
                        No active course enrollments were found.
                    </p>
                )}

                <div className="attendance-summary-grid">

                    {summary.map(item => (

                        <article
                            className="attendance-summary-card"
                            key={item.course_offering_id}
                        >

                            <div className="attendance-summary-title">
                                <h3>{item.course_name}</h3>
                                <span>{item.course_code}</span>
                            </div>


                            <div className="attendance-percentage">
                                {item.attendance_percentage}%
                            </div>


                            <div className="attendance-progress">

                                <div
                                    className="attendance-progress-fill"
                                    style={{
                                        width: `${Math.min(
                                            item.attendance_percentage,
                                            100
                                        )}%`
                                    }}
                                />

                            </div>


                            <p>
                                Present: {item.present_count}
                            </p>

                            <p>
                                Late: {item.late_count}
                            </p>

                            <p>
                                Absent: {item.absent_count}
                            </p>

                            <p>
                                Excused: {item.excused_count}
                            </p>

                            <p>
                                Completed Lectures: {item.total_sessions}
                            </p>

                            <p>
                                Required Attendance: {item.attendance_threshold}%
                            </p>


                            <div
                                className={
                                    item.is_defaulter
                                        ? "attendance-warning"
                                        : "attendance-good"
                                }
                            >

                                {item.is_defaulter
                                    ? "Below required attendance"
                                    : "Attendance requirement satisfied"}

                            </div>

                        </article>

                    ))}

                </div>

            </section>


            <section className="attendance-history-section">

                <h2>Attendance History</h2>

                {records.length === 0 && (
                    <p>
                        No attendance records are available yet.
                    </p>
                )}


                {records.length > 0 && (

                    <div className="attendance-table-wrapper">

                        <table className="attendance-table">

                            <thead>
                                <tr>
                                    <th>Course</th>
                                    <th>Session</th>
                                    <th>Date</th>
                                    <th>Status</th>
                                    <th>Method</th>
                                    <th>Marked At</th>
                                </tr>
                            </thead>


                            <tbody>

                                {records.map(record => (

                                    <tr key={record.attendance_id}>

                                        <td>
                                            <strong>{record.course_code}</strong>
                                            <span className="attendance-course-name">
                                                {record.course_name}
                                            </span>
                                        </td>

                                        <td>
                                            #{record.session_id}
                                        </td>

                                        <td>
                                            {record.session_date}
                                        </td>

                                        <td>
                                            <span
                                                className={
                                                    getStatusClass(record.status)
                                                }
                                            >
                                                {record.status.toUpperCase()}
                                            </span>
                                        </td>

                                        <td>
                                            {record.attendance_method}
                                        </td>

                                        <td>
                                            {new Date(
                                                record.marked_at
                                            ).toLocaleTimeString()}
                                        </td>

                                    </tr>

                                ))}

                            </tbody>

                        </table>

                    </div>

                )}

            </section>

        </main>
    );
}


export default StudentAttendance;