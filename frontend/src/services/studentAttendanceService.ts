import api from "./api";

import type {
    AttendanceSessionOption,
    AttendanceRecord,
    AttendanceSummary,
    MarkAttendanceResponse
} from "../types/studentAttendance";


const getActiveSessions = async (): Promise<AttendanceSessionOption[]> => {
    const response = await api.get(
        "/api/student/attendance/sessions"
    );

    return response.data;
};


const markAttendance = async (
    sessionId: number,
    verificationAttemptId: number
): Promise<MarkAttendanceResponse> => {
    const response = await api.post(
        `/api/student/attendance/mark/${sessionId}`,
        {
            verification_attempt_id: verificationAttemptId
        }
    );

    return response.data;
};


const getAttendanceRecords = async (
    courseOfferingId?: number
): Promise<AttendanceRecord[]> => {
    const response = await api.get(
        "/api/student/attendance/records",
        {
            params: courseOfferingId
                ? { course_offering_id: courseOfferingId }
                : {}
        }
    );

    return response.data;
};


const getAttendanceSummary = async (): Promise<AttendanceSummary[]> => {
    const response = await api.get(
        "/api/student/attendance/summary"
    );

    return response.data;
};


const studentAttendanceService = {
    getActiveSessions,
    markAttendance,
    getAttendanceRecords,
    getAttendanceSummary
};

export default studentAttendanceService;