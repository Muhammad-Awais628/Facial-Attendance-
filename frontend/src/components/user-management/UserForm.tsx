import { useState } from "react";

import type {
    StudentCreateData,
    TeacherCreateData
} from "../../types/user";

import "./UserForm.css";
import LookupSelect from "../LookupSelect";


interface Props {
    onCreateStudent: (
        data: StudentCreateData
    ) => Promise<void>;

    onCreateTeacher: (
        data: TeacherCreateData
    ) => Promise<void>;

    onClose: () => void;
}

function UserForm({
    onCreateStudent,
    onCreateTeacher,
    onClose
}: Props) {
    const [role, setRole] = useState<
        "student" | "teacher"
    >("student");

    const [fullName, setFullName] = useState("");
    const [email, setEmail] = useState("");
    const [password, setPassword] = useState("");

    const [registrationNumber, setRegistrationNumber] =
        useState("");

    const [employeeId, setEmployeeId] =
        useState("");

    const [departmentId, setDepartmentId] =
        useState("");

    const [programId, setProgramId] =
        useState("");

    const [sectionId, setSectionId] =
        useState("");

    const [error, setError] = useState("");
    const [loading, setLoading] = useState(false);

    async function handleSubmit(
        event: React.FormEvent<HTMLFormElement>
    ) {
        event.preventDefault();

        setError("");
        setLoading(true);

        try {
            if (role === "student") {
                await onCreateStudent({
                    full_name: fullName.trim(),

                    email: email.trim().toLowerCase(),

                    password,

                    registration_number:
                        registrationNumber.trim().toUpperCase(),

                    department_id: Number(departmentId),

                    program_id: Number(programId),

                    section_id: sectionId
                        ? Number(sectionId)
                        : null
                });
            } else {
                await onCreateTeacher({
                    full_name: fullName.trim(),

                    email: email.trim().toLowerCase(),

                    password,

                    employee_id:
                        employeeId.trim().toUpperCase(),

                    department_id: Number(departmentId)
                });
            }

            onClose();

        } catch (err) {
            setError(
                err instanceof Error
                    ? err.message
                    : "Could not create account."
            );
        } finally {
            setLoading(false);
        }
    }

    return (
        <div className="user-form-overlay">
            <form
                className="user-form"
                onSubmit={handleSubmit}
            >
                <div className="user-form-header">
                    <h2>Create Account</h2>

                    <button
                        type="button"
                        onClick={onClose}
                    >
                        ×
                    </button>
                </div>

                <label>Account Type</label>

                <select
                    value={role}
                    onChange={(event) =>
                        setRole(
                            event.target.value as
                            | "student"
                            | "teacher"
                        )
                    }
                >
                    <option value="student">
                        Student
                    </option>

                    <option value="teacher">
                        Teacher
                    </option>
                </select>

                <label>Full Name</label>

                <input
                    required
                    value={fullName}
                    onChange={(event) =>
                        setFullName(event.target.value)
                    }
                    placeholder="Enter full name"
                />

                <label>Institutional Email</label>

                <input
                    required
                    type="email"
                    value={email}
                    pattern={role === "student"
                        ? "[Ll]1[FfSs][0-9]{2}[A-Za-z]{4}[0-9]+@ucp\\.edu\\.pk"
                        : "[A-Za-z]+(\\.[A-Za-z]+)?@ucp\\.edu\\.pk"}
                    title="Use the university email shown in the example"
                    onChange={(event) =>
                        setEmail(event.target.value)
                    }
                    placeholder={
                        role === "student"
                            ? "l1f24bsse0385@ucp.edu.pk"
                            : "shoaib@ucp.edu.pk"
                    }
                />

                <small>
                    Email cannot be changed after account creation.
                </small>

                <label>Initial Password</label>

                <input
                    required
                    type="password"
                    minLength={8}
                    value={password}
                    onChange={(event) =>
                        setPassword(event.target.value)
                    }
                    placeholder="Minimum 8 characters"
                />

                <label>Department</label>

                <LookupSelect
                    kind="departments"
                    required
                    value={departmentId}
                    onChange={(value) => {
                        setDepartmentId(value);
                        setProgramId("");
                        setSectionId("");
                    }}
                />

                {role === "student" && (
                    <>
                        <label>Registration Number</label>

                        <input
                            required
                            value={registrationNumber}
                            pattern="[Ll]1[FfSs][0-9]{2}[A-Za-z]{4}[0-9]+"
                            title="Example: L1F24BSSE0385"
                            onChange={(event) =>
                                setRegistrationNumber(
                                    event.target.value
                                )
                            }
                            placeholder="L1F24BSSE0385"
                        />

                        <label>Program</label>

                        <LookupSelect
                            kind="programs"
                            required
                            value={programId}
                            filter={(p) => String(p.department_id) === departmentId}
                            onChange={(value) => {
                                setProgramId(value);
                                setSectionId("");
                            }}
                        />

                        <label>Section (optional)</label>

                        <LookupSelect
                            kind="sections"
                            value={sectionId}
                            filter={(s) => String(s.program_id) === programId}
                            onChange={setSectionId}
                        />
                    </>
                )}

                {role === "teacher" && (
                    <>
                        <label>Employee ID</label>

                        <input
                            required
                            value={employeeId}
                            onChange={(event) =>
                                setEmployeeId(event.target.value)
                            }
                            placeholder="Teacher employee ID"
                        />
                    </>
                )}

                {error && (
                    <div className="user-form-error">
                        {error}
                    </div>
                )}

                <div className="user-form-actions">
                    <button
                        type="button"
                        onClick={onClose}
                    >
                        Cancel
                    </button>

                    <button
                        type="submit"
                        disabled={loading}
                    >
                        {loading
                            ? "Creating..."
                            : "Create Account"}
                    </button>
                </div>
            </form>
        </div>
    );
}

export default UserForm;