import type { Timetable } from "../../types/timetable";
import "./TimetableTable.css";

interface Props {
    timetables: Timetable[];
    onDelete: (id: number) => void;
}

const days: Record<number, string> = {
    1: "Monday",
    2: "Tuesday",
    3: "Wednesday",
    4: "Thursday",
    5: "Friday",
    6: "Saturday",
    7: "Sunday"
};

export default function TimetableTable({
    timetables,
    onDelete
}: Props) {
    return (
        <div className="timetable-table-wrapper">
            <h2>Weekly Timetable</h2>

            {timetables.length === 0 ? (
                <p>No timetable entries found.</p>
            ) : (
                <table className="timetable-table">
                    <thead>
                        <tr>
                            <th>ID</th>
                            <th>Offering</th>
                            <th>Day</th>
                            <th>Start</th>
                            <th>End</th>
                            <th>Duration</th>
                            <th>Grace</th>
                            <th>Room</th>
                            <th>Status</th>
                            <th>Action</th>
                        </tr>
                    </thead>

                    <tbody>
                        {timetables.map((item) => (
                            <tr key={item.id}>
                                <td>{item.id}</td>
                                <td>{item.course_offering_id}</td>
                                <td>{days[item.day_of_week]}</td>
                                <td>{item.start_time.slice(0, 5)}</td>
                                <td>{item.end_time.slice(0, 5)}</td>
                                <td>60 minutes</td>
                                <td>{item.grace_period_minutes} min</td>
                                <td>{item.room_number || "-"}</td>
                                <td>
                                    {item.is_active ? "Active" : "Inactive"}
                                </td>
                                <td>
                                    <button
                                        className="timetable-delete"
                                        onClick={() => onDelete(item.id)}
                                    >
                                        Deactivate
                                    </button>
                                </td>
                            </tr>
                        ))}
                    </tbody>
                </table>
            )}
        </div>
    );
}