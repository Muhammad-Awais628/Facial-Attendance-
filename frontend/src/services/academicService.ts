import type { AcademicModule } from "../types/academics";

const API_BASE_URL = "http://127.0.0.1:8000/api/admin/academics";

function getToken(): string {
  // Use the same token storage key as existing AuthContext.
  const token = localStorage.getItem("access_token");

  if (!token) {
    throw new Error("Authentication token not found. Please log in again.");
  }

  return token;
}

async function request<T>(
  endpoint: string,
  method: string = "GET",
  body?: unknown
): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${endpoint}`, {
    method,
    headers: {
      "Content-Type": "application/json",
      Authorization: `Bearer ${getToken()}`,
    },
    body: body === undefined ? undefined : JSON.stringify(body),
  });

  if (!response.ok) {
    let message = "Request failed";

    try {
      const errorData = await response.json();
      message = errorData.detail || message;
    } catch {
      message = response.statusText || message;
    }

    throw new Error(message);
  }

  if (response.status === 204) {
    return undefined as T;
  }

  return response.json() as Promise<T>;
}

export const academicService = {
  getAll<T>(module: AcademicModule): Promise<T[]> {
    return request<T[]>(`/${module}`);
  },

  create<T>(module: AcademicModule, data: unknown): Promise<T> {
    return request<T>(`/${module}`, "POST", data);
  },

  update<T>(module: AcademicModule, id: number, data: unknown): Promise<T> {
    return request<T>(`/${module}/${id}`, "PUT", data);
  },

  delete(module: AcademicModule, id: number): Promise<{ success: boolean }> {
    return request(`/${module}/${id}`, "DELETE");
  },
};