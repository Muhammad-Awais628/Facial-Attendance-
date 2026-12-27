import type {
    Timetable,
    TimetableCreate,
    ScheduleException,
    ScheduleExceptionCreate,
    AttendanceSession
} from "../types/timetable";

const API_URL = `${import.meta.env.VITE_API_BASE_URL}/api/admin/timetable`;

function getHeaders() {
    const token = sessionStorage.getItem("access_token");

    return {
        "Content-Type": "application/json",
        Authorization: `Bearer ${token}`
    };
}

async function handleResponse<T>(response: Response): Promise<T> {
    if (!response.ok) {
        const error = await response.json();

        throw new Error(
            error.detail || "Request failed."
        );
    }

    return response.json();
}

export async function getTimetables(): Promise<Timetable[]> {
    const response = await fetch(`${API_URL}/`, {
        headers: getHeaders()
    });

    return handleResponse<Timetable[]>(response);
}

export async function createTimetable(
    data: TimetableCreate
): Promise<Timetable> {
    const response = await fetch(`${API_URL}/`, {
        method: "POST",
        headers: getHeaders(),
        body: JSON.stringify(data)
    });

    return handleResponse<Timetable>(response);
}

export async function updateTimetable(
    id: number,
    data: Partial<TimetableCreate>
): Promise<Timetable> {
    const response = await fetch(`${API_URL}/${id}`, {
        method: "PUT",
        headers: getHeaders(),
        body: JSON.stringify(data)
    });

    return handleResponse<Timetable>(response);
}

export async function deleteTimetable(
    id: number
): Promise<{ success: boolean; message: string }> {
    const response = await fetch(`${API_URL}/${id}`, {
        method: "DELETE",
        headers: getHeaders()
    });

    return handleResponse(response);
}

export async function getScheduleExceptions(): Promise<ScheduleException[]> {
    const response = await fetch(`${API_URL}/exceptions`, {
        headers: getHeaders()
    });

    return handleResponse<ScheduleException[]>(response);
}

export async function createScheduleException(
    data: ScheduleExceptionCreate
): Promise<ScheduleException> {
    const response = await fetch(`${API_URL}/exceptions`, {
        method: "POST",
        headers: getHeaders(),
        body: JSON.stringify(data)
    });

    return handleResponse<ScheduleException>(response);
}

export async function deleteScheduleException(
    id: number
): Promise<{ success: boolean; message: string }> {
    const response = await fetch(`${API_URL}/exceptions/${id}`, {
        method: "DELETE",
        headers: getHeaders()
    });

    return handleResponse(response);
}

export async function getAttendanceSessions(
    targetDate?: string
): Promise<AttendanceSession[]> {
    const url = targetDate
        ? `${API_URL}/sessions?target_date=${targetDate}`
        : `${API_URL}/sessions`;

    const response = await fetch(url, {
        headers: getHeaders()
    });

    return handleResponse<AttendanceSession[]>(response);
}

export async function generateSessions(
    targetDate: string
): Promise<{
    success: boolean;
    date: string;
    created_sessions: number;
}> {
    const response = await fetch(
        `${API_URL}/generate/${targetDate}`,
        {
            method: "POST",
            headers: getHeaders()
        }
    );

    return handleResponse(response);
}