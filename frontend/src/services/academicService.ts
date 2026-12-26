import axios from "axios";

import api from "./api";

import type { AcademicModule } from "../types/academics";

const API_BASE_URL = "/api/admin/academics";


function getErrorMessage(error: unknown): string {

    if (axios.isAxiosError(error)) {

        const detail = error.response?.data?.detail;

        if (typeof detail === "string") {
            return detail;
        }

        if (Array.isArray(detail)) {

            return detail.map((item) => {

                if (
                    typeof item === "object" &&
                    item !== null &&
                    "msg" in item
                ) {
                    return String(item.msg);
                }

                return String(item);

            }).join(", ");
        }

        return error.message || "Request failed.";
    }

    return error instanceof Error
        ? error.message
        : "Unexpected error occurred.";
}


async function request<T>(
    endpoint: string,
    method: "GET" | "POST" | "PUT" | "DELETE" = "GET",
    body?: unknown
): Promise<T> {

    try {

        const response = await api.request<T>({
            url: `${API_BASE_URL}${endpoint}`,
            method,
            data: body
        });

        return response.data;

    } catch (error) {

        throw new Error(getErrorMessage(error));

    }
}


export const academicService = {

    getAll<T>(module: AcademicModule): Promise<T[]> {

        return request<T[]>(`/${module}`);

    },


    create<T>(
        module: AcademicModule,
        data: unknown
    ): Promise<T> {

        return request<T>(
            `/${module}`,
            "POST",
            data
        );

    },


    update<T>(
        module: AcademicModule,
        id: number,
        data: unknown
    ): Promise<T> {

        return request<T>(
            `/${module}/${id}`,
            "PUT",
            data
        );

    },


    delete(
        module: AcademicModule,
        id: number
    ): Promise<{
        success: boolean;
        message?: string;
    }> {

        return request(
            `/${module}/${id}`,
            "DELETE"
        );

    }

};
