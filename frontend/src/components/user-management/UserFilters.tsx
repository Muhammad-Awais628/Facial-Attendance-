import "./UserFilters.css";

interface Props {
    search: string;
    role: string;

    onSearchChange: (value: string) => void;
    onRoleChange: (value: string) => void;
}

function UserFilters({
    search,
    role,
    onSearchChange,
    onRoleChange
}: Props) {
    return (
        <div className="user-filters">
            <input
                type="text"
                placeholder="Search name or email..."
                value={search}
                onChange={(event) =>
                    onSearchChange(event.target.value)
                }
            />

            <select
                value={role}
                onChange={(event) =>
                    onRoleChange(event.target.value)
                }
            >
                <option value="all">
                    All Roles
                </option>

                <option value="student">
                    Students
                </option>

                <option value="teacher">
                    Teachers
                </option>

                <option value="admin">
                    Admins
                </option>
            </select>
        </div>
    );
}

export default UserFilters;