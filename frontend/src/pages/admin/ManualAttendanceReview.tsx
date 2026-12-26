import { useEffect, useState } from "react";
import api from "../../services/api";
import "./ManualAttendanceReview.css";

interface ReviewItem {
    log_id: number;
    attendance_id: number;
    student_id: number;
    registration_number: string;
    student_name: string;
    teacher_id: number;
    teacher_name: string;
    session_id: number;
    course_code: string;
    course_name: string;
    attendance_status: string;
    reason_code: string;
    explanation: string;
    review_status: string;
    created_at: string | null;
}

function ManualAttendanceReview() {
    const [items, setItems] = useState<ReviewItem[]>([]);
    const [notes, setNotes] = useState<Record<number, string>>({});
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState("");
    const [message, setMessage] = useState("");

    useEffect(() => {
        loadReviews();
    }, []);

    async function loadReviews() {
        setLoading(true);
        setError("");

        try {
            const response = await api.get(
                "/api/admin/attendance/manual-review"
            );

            setItems(response.data);
        } catch (err: any) {
            setError(
                err.response?.data?.detail ||
                "Could not load manual attendance reviews."
            );
        } finally {
            setLoading(false);
        }
    }

    async function submitReview(
        logId: number,
        decision: "reviewed" | "disputed"
    ) {
        const reviewNote = notes[logId]?.trim();

        if (!reviewNote || reviewNote.length < 3) {
            setError("Enter a review note before submitting.");
            return;
        }

        setError("");
        setMessage("");

        try {
            const response = await api.post(
                `/api/admin/attendance/manual-review/${logId}`,
                {
                    decision,
                    review_note: reviewNote
                }
            );

            setMessage(response.data.message);
            await loadReviews();
        } catch (err: any) {
            setError(
                err.response?.data?.detail ||
                "Could not submit review."
            );
        }
    }

    return (
        <main className="manual-review-page">
            <header className="manual-review-header">
                <div>
                    <h1>Manual Attendance Review</h1>
                    <p>Review attendance entries submitted by teachers.</p>
                </div>

                <button onClick={loadReviews}>Refresh</button>
            </header>

            {error && <div className="manual-review-error">{error}</div>}
            {message && <div className="manual-review-success">{message}</div>}
            {loading && <p>Loading pending reviews...</p>}

            {!loading && items.length === 0 && (
                <div className="manual-review-empty">
                    No pending manual attendance reviews.
                </div>
            )}

            <section className="manual-review-list">
                {items.map(item => (
                    <article
                        className="manual-review-card"
                        key={item.log_id}
                    >
                        <h2>{item.course_name} ({item.course_code})</h2>

                        <p>
                            <strong>Student:</strong> {item.student_name}
                        </p>

                        <p>
                            <strong>Registration:</strong> {item.registration_number}
                        </p>

                        <p>
                            <strong>Teacher:</strong> {item.teacher_name}
                        </p>

                        <p>
                            <strong>Session:</strong> #{item.session_id}
                        </p>

                        <p>
                            <strong>Status:</strong> {item.attendance_status}
                        </p>

                        <p>
                            <strong>Reason:</strong> {item.reason_code}
                        </p>

                        <p>
                            <strong>Explanation:</strong> {item.explanation}
                        </p>

                        <p>
                            <strong>Submitted:</strong>{" "}
                            {item.created_at
                                ? new Date(item.created_at).toLocaleString()
                                : "-"}
                        </p>

                        <label>
                            Admin Review Note
                            <textarea
                                rows={3}
                                value={notes[item.log_id] || ""}
                                onChange={e =>
                                    setNotes(previous => ({
                                        ...previous,
                                        [item.log_id]: e.target.value
                                    }))
                                }
                                placeholder="Explain your review decision."
                            />
                        </label>

                        <div className="manual-review-actions">
                            <button
                                onClick={() =>
                                    submitReview(item.log_id, "reviewed")
                                }
                            >
                                Approve / Reviewed
                            </button>

                            <button
                                className="manual-review-dispute"
                                onClick={() =>
                                    submitReview(item.log_id, "disputed")
                                }
                            >
                                Dispute
                            </button>
                        </div>
                    </article>
                ))}
            </section>
        </main>
    );
}

export default ManualAttendanceReview;