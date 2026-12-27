import { useEffect, useState } from "react";
import { confirmDialog, toast } from "../../components/feedback/feedback";


import type {
    Timetable,
    ScheduleException,
    TimetableCreate,
    ScheduleExceptionCreate
} from "../../types/timetable";

import {
    getTimetables,
    createTimetable,
    deleteTimetable,
    getScheduleExceptions,
    createScheduleException,
    deleteScheduleException
} from "../../services/timetableService";

import TimetableForm from "../../components/timetable/TimetableForm";
import TimetableTable from "../../components/timetable/TimetableTable";
import ScheduleExceptionForm from "../../components/timetable/ScheduleExceptionForm";

import "./TimetableManagement.css";

export default function TimetableManagement() {
    const [timetables, setTimetables] = useState<Timetable[]>([]);
    const [exceptions, setExceptions] = useState<ScheduleException[]>([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState("");
    const [message, setMessage] = useState("");

    async function loadData() {
        setLoading(true);
        setError("");

        try {
            const timetableData = await getTimetables();
            const exceptionData = await getScheduleExceptions();

            setTimetables(timetableData);
            setExceptions(exceptionData);

        } catch (err) {
            setError(
                err instanceof Error
                    ? err.message
                    : "Unable to load timetable."
            );

        } finally {
            setLoading(false);
        }
    }

    useEffect(() => {
        loadData();
    }, []);

    async function handleCreateTimetable(data: TimetableCreate) {
        await createTimetable(data);

        setMessage("Timetable created successfully.");

        await loadData();
    }

    async function handleDeleteTimetable(id: number) {
        const confirmed = await confirmDialog(
            "Deactivate this timetable?",
            "Deactivate"
        );

        if (!confirmed) {
            return;
        }

        try {
            await deleteTimetable(id);

            toast("Timetable deactivated.");

            await loadData();

        } catch (err) {
            setError(
                err instanceof Error
                    ? err.message
                    : "Unable to deactivate timetable."
            );
        }
    }

    async function handleCreateException(
        data: ScheduleExceptionCreate
    ) {
        await createScheduleException(data);

        setMessage("Lecture exception created.");

        await loadData();
    }

    async function handleDeleteException(id: number) {
        const confirmed = await confirmDialog(
            "Delete this schedule exception?",
            "Delete"
        );

        if (!confirmed) {
            return;
        }

        try {
            await deleteScheduleException(id);

            toast("Exception deleted.");

            await loadData();

        } catch (err) {
            setError(
                err instanceof Error
                    ? err.message
                    : "Unable to delete exception."
            );
        }
    }

    return (
        <main className="timetable-management">
            <header className="timetable-management-header">
                <div>
                    <h1>Timetable Management</h1>

                    <p>
                        Manage 60-minute lectures and automatic attendance
                        sessions.
                    </p>
                </div>

                <button onClick={loadData}>
                    Refresh
                </button>
            </header>

            {loading && <p>Loading timetable...</p>}

            {error && (
                <div className="timetable-message error">
                    {error}
                </div>
            )}

            {message && (
                <div className="timetable-message success">
                    {message}
                </div>
            )}

            <section>
                <TimetableForm onSubmit={handleCreateTimetable} />
            </section>

            <section>
                <TimetableTable
                    timetables={timetables}
                    onDelete={handleDeleteTimetable}
                />
            </section>

            <section>
                <ScheduleExceptionForm
                    timetables={timetables}
                    onSubmit={handleCreateException}
                />
            </section>

            <section className="timetable-exceptions">
                <h2>Scheduled Exceptions</h2>

                {exceptions.length === 0 ? (
                    <p>No exceptions found.</p>
                ) : (
                    <div className="exception-list">
                        {exceptions.map((item) => (
                            <article key={item.id} className="exception-card">
                                <div>
                                    <strong>
                                        {item.exception_type.toUpperCase()}
                                    </strong>

                                    <p>
                                        Timetable #{item.timetable_id}
                                    </p>

                                    <p>
                                        Date: {item.exception_date}
                                    </p>

                                    <p>
                                        Reason: {item.reason}
                                    </p>

                                    {item.exception_type === "rescheduled" && (
                                        <p>
                                            New time:{" "}
                                            {item.replacement_start_time?.slice(0, 5)}
                                            {" - "}
                                            {item.replacement_end_time?.slice(0, 5)}
                                        </p>
                                    )}
                                </div>

                                <button
                                    onClick={() => handleDeleteException(item.id)}
                                >
                                    Delete
                                </button>
                            </article>
                        ))}
                    </div>
                )}
            </section>
        </main>
    );
}