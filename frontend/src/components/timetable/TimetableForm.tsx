
import { useState } from "react";
import type { TimetableCreate } from "../../types/timetable";
import "./TimetableForm.css";

interface Props {
    onSubmit: (data: TimetableCreate) => Promise<void>;
}

export default function TimetableForm({ onSubmit }: Props) {
    const [courseOfferingId, setCourseOfferingId] = useState("");
    const [dayOfWeek, setDayOfWeek] = useState("1");
    const [startTime, setStartTime] = useState("08:00");
    const [endTime, setEndTime] = useState("09:00");
    const [gracePeriod, setGracePeriod] = useState("15");
    const [roomNumber, setRoomNumber] = useState("");
    const [startDate, setStartDate] = useState("");
    const [endDate, setEndDate] = useState("");

    const [error, setError] = useState("");

    // Get today's date according to Pakistan time
    const pakistanToday = new Intl.DateTimeFormat("en-CA", {
        timeZone: "Asia/Karachi",
        year: "numeric",
        month: "2-digit",
        day: "2-digit"
    }).format(new Date());

    function validateDuration() {
        const start = startTime.split(":").map(Number);
        const end = endTime.split(":").map(Number);

        const startMinutes = start[0] * 60 + start[1];
        const endMinutes = end[0] * 60 + end[1];

        return endMinutes - startMinutes === 60;
    }

    async function handleSubmit(
        event: React.FormEvent<HTMLFormElement>
    ) {
        event.preventDefault();

        if (!validateDuration()) {
            setError("Each lecture must be exactly 60 minutes.");
            return;
        }

        if (!courseOfferingId || !startDate) {
            setError("Course offering and start date are required.");
            return;
        }

        // Prevent past dates
        if (startDate < pakistanToday) {
            setError("Effective start date cannot be in the past.");
            return;
        }

        if (endDate && endDate < startDate) {
            setError("Effective end date cannot be earlier than start date.");
            return;
        }

        setError("");

        try {
            await onSubmit({
                course_offering_id: Number(courseOfferingId),
                day_of_week: Number(dayOfWeek),
                start_time: startTime,
                end_time: endTime,
                grace_period_minutes: Number(gracePeriod),
                room_number: roomNumber,
                effective_start_date: startDate,
                effective_end_date: endDate || null
            });

            setCourseOfferingId("");
            setRoomNumber("");
            setStartDate("");
            setEndDate("");
            setError("");

        } catch (err) {
            setError(
                err instanceof Error
                    ? err.message
                    : "Unable to create timetable."
            );
        }
    }

    return (
        <form className="timetable-form" onSubmit={handleSubmit}>
            <h2>Create Lecture Timetable</h2>

            <label>
                Course Offering ID
                <input
                    type="number"
                    min="1"
                    value={courseOfferingId}
                    onChange={(e) => setCourseOfferingId(e.target.value)}
                    required
                />
            </label>

            <label>
                Day
                <select
                    value={dayOfWeek}
                    onChange={(e) => setDayOfWeek(e.target.value)}
                >
                    <option value="1">Monday</option>
                    <option value="2">Tuesday</option>
                    <option value="3">Wednesday</option>
                    <option value="4">Thursday</option>
                    <option value="5">Friday</option>
                    <option value="6">Saturday</option>
                    <option value="7">Sunday</option>
                </select>
            </label>

            <label>
                Lecture Start
                <input
                    type="time"
                    value={startTime}
                    onChange={(e) => setStartTime(e.target.value)}
                    required
                />
            </label>

            <label>
                Lecture End
                <input
                    type="time"
                    value={endTime}
                    onChange={(e) => setEndTime(e.target.value)}
                    required
                />
            </label>

            <p className="timetable-duration">
                Every lecture is exactly 60 minutes.
            </p>

            <label>
                Grace Period (minutes)
                <input
                    type="number"
                    min="0"
                    max="60"
                    value={gracePeriod}
                    onChange={(e) => setGracePeriod(e.target.value)}
                />
            </label>

            <label>
                Room
                <input
                    type="text"
                    value={roomNumber}
                    onChange={(e) => setRoomNumber(e.target.value)}
                />
            </label>

            <label>
                Effective Start Date
                <input
                    type="date"
                    min={pakistanToday}
                    value={startDate}
                    onChange={(e) => setStartDate(e.target.value)}
                    required
                />
            </label>

            <label>
                Effective End Date
                <input
                    type="date"
                    min={startDate || pakistanToday}
                    value={endDate}
                    onChange={(e) => setEndDate(e.target.value)}
                />
            </label>

            {error && (
                <p className="timetable-error">{error}</p>
            )}

            <button type="submit">
                Create Timetable
            </button>
        </form>
    );
}
