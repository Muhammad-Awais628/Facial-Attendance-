
import { useState } from "react";
import type {
    ScheduleExceptionCreate,
    Timetable
} from "../../types/timetable";

import "./ScheduleExceptionForm.css";

interface Props {
    timetables: Timetable[];
    onSubmit: (data: ScheduleExceptionCreate) => Promise<void>;
}

export default function ScheduleExceptionForm({
    timetables,
    onSubmit
}: Props) {
    const [timetableId, setTimetableId] = useState("");
    const [exceptionDate, setExceptionDate] = useState("");
    const [exceptionType, setExceptionType] = useState<
        "cancelled" | "rescheduled"
    >("cancelled");

    const [replacementStart, setReplacementStart] = useState("08:00");
    const [replacementEnd, setReplacementEnd] = useState("08:00");
    const [reason, setReason] = useState("");
    const [error, setError] = useState("");

    // Get today's date according to Pakistan time
    const pakistanToday = new Intl.DateTimeFormat("en-CA", {
        timeZone: "Asia/Karachi",
        year: "numeric",
        month: "2-digit",
        day: "2-digit"
    }).format(new Date());

    async function handleSubmit(
        event: React.FormEvent<HTMLFormElement>
    ) {
        event.preventDefault();

        if (!timetableId || !exceptionDate || !reason.trim()) {
            setError("Please fill all required fields.");
            return;
        }

        // Prevent past exception dates
        if (exceptionDate < pakistanToday) {
            setError("Exception date cannot be in the past.");
            return;
        }

        if (exceptionType === "rescheduled") {
            const start = replacementStart.split(":").map(Number);
            const end = replacementEnd.split(":").map(Number);

            const startMinutes = start[0] * 60 + start[1];
            const endMinutes = end[0] * 60 + end[1];

            if (endMinutes - startMinutes !== 60) {
                setError("Rescheduled lecture must be exactly 60 minutes.");
                return;
            }
        }

        setError("");

        try {
            await onSubmit({
                timetable_id: Number(timetableId),
                exception_date: exceptionDate,
                exception_type: exceptionType,
                replacement_start_time:
                    exceptionType === "rescheduled"
                        ? replacementStart
                        : null,
                replacement_end_time:
                    exceptionType === "rescheduled"
                        ? replacementEnd
                        : null,
                reason: reason.trim()
            });

            setReason("");
            setExceptionDate("");
            setError("");

        } catch (err) {
            setError(
                err instanceof Error
                    ? err.message
                    : "Unable to create exception."
            );
        }
    }

    return (
        <form className="schedule-exception-form" onSubmit={handleSubmit}>
            <h2>Lecture Exception</h2>

            <label>
                Timetable Entry
                <select
                    value={timetableId}
                    onChange={(e) => setTimetableId(e.target.value)}
                    required
                >
                    <option value="">Select timetable</option>

                    {timetables.map((item) => (
                        <option key={item.id} value={item.id}>
                            Timetable #{item.id} — Offering #
                            {item.course_offering_id}
                        </option>
                    ))}
                </select>
            </label>

            <label>
                Date
                <input
                    type="date"
                    min={pakistanToday}
                    value={exceptionDate}
                    onChange={(e) => setExceptionDate(e.target.value)}
                    required
                />
            </label>

            <label>
                Exception Type
                <select
                    value={exceptionType}
                    onChange={(e) =>
                        setExceptionType(
                            e.target.value as "cancelled" | "rescheduled"
                        )
                    }
                >
                    <option value="cancelled">Cancelled</option>
                    <option value="rescheduled">Rescheduled</option>
                </select>
            </label>

            {exceptionType === "rescheduled" && (
                <>
                    <label>
                        New Start Time
                        <input
                            type="time"
                            value={replacementStart}
                            onChange={(e) => setReplacementStart(e.target.value)}
                            required
                        />
                    </label>

                    <label>
                        New End Time
                        <input
                            type="time"
                            value={replacementEnd}
                            onChange={(e) => setReplacementEnd(e.target.value)}
                            required
                        />
                    </label>

                    <p className="exception-duration">
                        Rescheduled lecture must be 60 minutes.
                    </p>
                </>
            )}

            <label>
                Reason
                <textarea
                    value={reason}
                    onChange={(e) => setReason(e.target.value)}
                    minLength={3}
                    maxLength={500}
                    required
                />
            </label>

            {error && <p className="exception-error">{error}</p>}

            <button type="submit">Save Exception</button>
        </form>
    );
}
