import type { User } from "../../types/user";

import "./UserTable.css";

interface Props {
    users: User[];

    onEdit: (user: User) => void;
    onToggleStatus: (user: User) => void;
}

function UserTable({
    users,
    onEdit,
    onToggleStatus
}: Props) {
    if (users.length === 0) {
        return (
            <div className="user-empty">
                No users found.
            </div>
        );
    }

    return (
        <div className="user-table-wrapper">
            <table className="user-table">
                <thead>
                    <tr>
                        <th>Name</th>
                        <th>Email</th>
                        <th>Role</th>
                        <th>Status</th>
                        <th>Actions</th>
                    </tr>
                </thead>

                <tbody>
                    {users.map((user) => (
                        <tr key={user.id}>
                            <td>{user.full_name}</td>

                            <td>
                                {user.email}
                            </td>

                            <td>
                                <span
                                    className={`role-tag ${user.role}`}
                                >
                                    {user.role}
                                </span>
                            </td>

                            <td>
                                <span
                                    className={
                                        user.is_active
                                            ? "status-active"
                                            : "status-inactive"
                                    }
                                >
                                    {user.is_active
                                        ? "Active"
                                        : "Inactive"}
                                </span>
                            </td>

                            <td className="user-actions">
                                <button
                                    onClick={() =>
                                        onEdit(user)
                                    }
                                    disabled={
                                        user.role === "admin"
                                    }
                                >
                                    Edit Name
                                </button>

                                <button
                                    onClick={() =>
                                        onToggleStatus(user)
                                    }
                                    disabled={
                                        user.role === "admin"
                                    }
                                >
                                    {user.is_active
                                        ? "Deactivate"
                                        : "Activate"}
                                </button>
                            </td>
                        </tr>
                    ))}
                </tbody>
            </table>
        </div>
    );
}

export default UserTable;