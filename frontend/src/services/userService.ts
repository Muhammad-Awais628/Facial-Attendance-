import type {
    User,
    UserListResponse,
    StudentCreateData,
    TeacherCreateData,
    UserUpdateData
} from "../types/user";

const API_URL =
    `${import.meta.env.VITE_API_BASE_URL}/api/admin/users`;


function getToken(): string {
    const token = sessionStorage.getItem(
        "access_token"
    );

    if (!token) {
        throw new Error(
            "Authentication token not found."
        );
    }

    return token;
}


async function apiRequest<T>(
    endpoint: string,
    method: string = "GET",
    body?: unknown
): Promise<T> {
    const response = await fetch(
        `${API_URL}${endpoint}`,
        {
            method,

            headers: {
                "Content-Type": "application/json",
                Authorization: `Bearer ${getToken()}`
            },

            body: body
                ? JSON.stringify(body)
                : undefined
        }
    );

    const data = await response.json().catch(
        () => null
    );

    if (!response.ok) {
        throw new Error(
            data?.detail || "Request failed."
        );
    }

    return data as T;
}


export const userService = {
    createStudent(
        data: StudentCreateData
    ) {
        return apiRequest<User>(
            "/students",
            "POST",
            data
        );
    },

    createTeacher(
        data: TeacherCreateData
    ) {
        return apiRequest<User>(
            "/teachers",
            "POST",
            data
        );
    },

    getUsers(
        search: string,
        role: string,
        page: number = 1,
        pageSize: number = 20
    ) {
        const params = new URLSearchParams({
            search,
            role,
            page: String(page),
            page_size: String(pageSize)
        });

        return apiRequest<UserListResponse>(
            `?${params.toString()}`
        );
    },

    getUser(id: number) {
        return apiRequest<User>(
            `/${id}`
        );
    },

    updateUser(
        id: number,
        data: UserUpdateData
    ) {
        return apiRequest<User>(
            `/${id}`,
            "PATCH",
            data
        );
    },

    updateStatus(
        id: number,
        isActive: boolean
    ) {
        return apiRequest<User>(
            `/${id}/status`,
            "PATCH",
            {
                is_active: isActive
            }
        );
    }
};