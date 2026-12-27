import { useEffect, useState } from "react";
import { askText, confirmDialog, toast } from "../../components/feedback/feedback";

import UserFilters from "../../components/user-management/UserFilters";
import UserTable from "../../components/user-management/UserTable";
import UserForm from "../../components/user-management/UserForm";

import { userService } from "../../services/userService";

import type {
    User,
    StudentCreateData,
    TeacherCreateData
} from "../../types/user";

import "./UserManagement.css";


function UserManagement() {
    const [users, setUsers] = useState<User[]>([]);
    const [total, setTotal] = useState(0);

    const [search, setSearch] = useState("");
    const [role, setRole] = useState("all");

    const [page, setPage] = useState(1);

    const [showForm, setShowForm] = useState(false);

    const [loading, setLoading] = useState(false);

    const [error, setError] = useState("");
    const [success, setSuccess] = useState("");


    async function loadUsers() {
        setLoading(true);
        setError("");

        try {
            const result = await userService.getUsers(
                search,
                role,
                page,
                20
            );

            setUsers(result.users);
            setTotal(result.total);

        } catch (err) {
            setError(
                err instanceof Error
                    ? err.message
                    : "Could not load users."
            );
        } finally {
            setLoading(false);
        }
    }


    useEffect(() => {
        loadUsers();
    }, [search, role, page]);


    async function createStudent(
        data: StudentCreateData
    ) {
        await userService.createStudent(data);

        setSuccess(
            "Student account created successfully."
        );

        await loadUsers();
    }


    async function createTeacher(
        data: TeacherCreateData
    ) {
        await userService.createTeacher(data);

        setSuccess(
            "Teacher account created successfully."
        );

        await loadUsers();
    }


    async function editUser(user: User) {
        if (user.role === "admin") {
            return;
        }

        const fullName = await askText(
            "Edit full name",
            user.full_name
        );

        if (
            fullName === null ||
            !fullName.trim()
        ) {
            return;
        }

        try {
            await userService.updateUser(
                user.id,
                {
                    full_name: fullName.trim()
                }
            );

            toast(
                "User name updated successfully."
            );

            await loadUsers();

        } catch (err) {
            setError(
                err instanceof Error
                    ? err.message
                    : "Could not update user."
            );
        }
    }


    async function toggleStatus(user: User) {
        if (user.role === "admin") {
            return;
        }

        const action = user.is_active
            ? "deactivate"
            : "activate";

        const confirmed = await confirmDialog(
            `Are you sure you want to ${action} ${user.full_name}?`,
            "Confirm"
        );

        if (!confirmed) {
            return;
        }

        try {
            await userService.updateStatus(
                user.id,
                !user.is_active
            );

            toast(
                `Account ${action}d successfully.`
            );

            await loadUsers();

        } catch (err) {
            setError(
                err instanceof Error
                    ? err.message
                    : "Could not update account status."
            );
        }
    }


    return (
        <div className="user-management-page">
            <div className="user-management-header">
                <div>
                    <h1>User Management</h1>

                    <p>
                        Create and manage student and teacher accounts.
                    </p>
                </div>

                <button
                    className="user-create-button"
                    onClick={() => setShowForm(true)}
                >
                    + Create Account
                </button>
            </div>

            <div className="user-summary-card">
                <span>Total Registered Users</span>
                <strong>{total}</strong>
            </div>

            {success && (
                <div className="user-success">
                    {success}
                </div>
            )}

            {error && (
                <div className="user-error">
                    {error}
                </div>
            )}

            <UserFilters
                search={search}
                role={role}
                onSearchChange={(value) => {
                    setSearch(value);
                    setPage(1);
                }}
                onRoleChange={(value) => {
                    setRole(value);
                    setPage(1);
                }}
            />

            {loading ? (
                <div className="user-loading">
                    Loading users...
                </div>
            ) : (
                <UserTable
                    users={users}
                    onEdit={editUser}
                    onToggleStatus={toggleStatus}
                />
            )}

            <div className="user-pagination">
                <button
                    disabled={page <= 1}
                    onClick={() => setPage(page - 1)}
                >
                    Previous
                </button>

                <span>
                    Page {page}
                </span>

                <button
                    disabled={page * 20 >= total}
                    onClick={() => setPage(page + 1)}
                >
                    Next
                </button>
            </div>

            {showForm && (
                <UserForm
                    onCreateStudent={createStudent}
                    onCreateTeacher={createTeacher}
                    onClose={() => setShowForm(false)}
                />
            )}
        </div>
    );
}

export default UserManagement;