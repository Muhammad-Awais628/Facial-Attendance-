
import { useEffect, useState } from "react";

import "./AcademicForm.css";

import type { AcademicModule } from "../../types/academics";


interface AcademicFormProps {
    module: AcademicModule;
    record: Record<string, unknown> | null;
    onSubmit: (data: Record<string, unknown>) => Promise<void>;
    onCancel: () => void;
}


type FieldConfig = {
    name: string;
    label: string;
    type?: string;
    required?: boolean;
    numeric?: boolean;
    json?: boolean;
};


const fields: Record<AcademicModule, FieldConfig[]> = {

    departments: [
        {
            name: "department_name",
            label: "Department Name",
            required: true
        },
        {
            name: "department_code",
            label: "Department Code",
            required: true
        }
    ],


    terms: [
        {
            name: "term_name",
            label: "Term Name",
            required: true
        },
        {
            name: "start_date",
            label: "Start Date",
            type: "date",
            required: true
        },
        {
            name: "end_date",
            label: "End Date",
            type: "date",
            required: true
        },
        {
            name: "status",
            label: "Status (upcoming / active / completed)",
            required: true
        }
    ],


    programs: [
        {
            name: "program_name",
            label: "Program Name",
            required: true
        },
        {
            name: "program_code",
            label: "Program Code",
            required: true
        },
        {
            name: "department_id",
            label: "Department ID",
            numeric: true,
            required: true
        },
        {
            name: "duration_years",
            label: "Duration in Years",
            numeric: true
        }
    ],


    sections: [
        {
            name: "section_name",
            label: "Section Name",
            required: true
        },
        {
            name: "program_id",
            label: "Program ID",
            numeric: true,
            required: true
        },
        {
            name: "semester_number",
            label: "Semester Number",
            numeric: true,
            required: true
        },
        {
            name: "academic_term_id",
            label: "Academic Term ID",
            numeric: true
        }
    ],


    courses: [
        {
            name: "course_code",
            label: "Course Code",
            required: true
        },
        {
            name: "course_name",
            label: "Course Name",
            required: true
        },
        {
            name: "credit_hours",
            label: "Credit Hours",
            numeric: true,
            required: true
        },
        {
            name: "department_id",
            label: "Department ID",
            numeric: true
        },
        {
            name: "description",
            label: "Description"
        }
    ],


    offerings: [
        {
            name: "course_id",
            label: "Course ID",
            numeric: true,
            required: true
        },
        {
            name: "teacher_id",
            label: "Teacher ID",
            numeric: true,
            required: true
        },
        {
            name: "section_id",
            label: "Section ID",
            numeric: true,
            required: true
        },
        {
            name: "academic_term_id",
            label: "Academic Term ID",
            numeric: true,
            required: true
        },
        {
            name: "classroom",
            label: "Classroom"
        },
        {
            name: "schedule",
            label: 'Schedule JSON (example: {"day":"Monday","start":"08:00","end":"09:00"})',
            json: true
        },
        {
            name: "attendance_threshold",
            label: "Attendance Threshold (%)",
            numeric: true,
            required: true
        }
    ],


    enrollments: [
        {
            name: "student_id",
            label: "Student ID",
            numeric: true,
            required: true
        },
        {
            name: "course_offering_id",
            label: "Course Offering ID",
            numeric: true,
            required: true
        },
        {
            name: "status",
            label: "Status (active / dropped / completed)",
            required: true
        }
    ]

};


export default function AcademicForm({
    module,
    record,
    onSubmit,
    onCancel
}: AcademicFormProps) {

    const [formData, setFormData] =
        useState<Record<string, string>>({});

    const [saving, setSaving] = useState(false);

    const [error, setError] = useState("");


    useEffect(() => {

        const initial: Record<string, string> = {};

        fields[module].forEach((field) => {

            const value = record?.[field.name];

            if (
                field.json &&
                value &&
                typeof value === "object"
            ) {

                initial[field.name] = JSON.stringify(value);

            } else {

                initial[field.name] =
                    value === null || value === undefined
                        ? ""
                        : String(value);

            }

        });

        setFormData(initial);
        setError("");

    }, [module, record]);


    function handleChange(name: string, value: string) {

        setFormData((previous) => ({
            ...previous,
            [name]: value
        }));

    }


    async function handleSubmit(
        event: React.FormEvent<HTMLFormElement>
    ) {

        event.preventDefault();

        setSaving(true);
        setError("");

        try {

            const payload: Record<string, unknown> = {};

            for (const field of fields[module]) {

                const value =
                    formData[field.name]?.trim() ?? "";

                if (value === "") {

                    if (field.required) {
                        throw new Error(
                            `${field.label} is required`
                        );
                    }

                    payload[field.name] = null;
                    continue;

                }


                if (field.numeric) {

                    const numberValue = Number(value);

                    if (!Number.isFinite(numberValue)) {
                        throw new Error(
                            `${field.label} must be a valid number`
                        );
                    }

                    payload[field.name] = numberValue;

                } else if (field.json) {

                    try {

                        payload[field.name] = JSON.parse(value);

                    } catch {

                        throw new Error(
                            `${field.label} must contain valid JSON`
                        );

                    }

                } else {

                    payload[field.name] = value;

                }

            }

            await onSubmit(payload);

        } catch (err) {

            setError(
                err instanceof Error
                    ? err.message
                    : "Unable to save record"
            );

        } finally {

            setSaving(false);

        }

    }


    return (

        <form
            className="academic-form"
            onSubmit={handleSubmit}
        >

            <h3>
                {record
                    ? "Edit Academic Record"
                    : "Add Academic Record"}
            </h3>


            {fields[module].map((field) => (

                <div
                    className="academic-form-field"
                    key={field.name}
                >

                    <label htmlFor={field.name}>
                        {field.label}
                    </label>

                    <input
                        id={field.name}
                        type={field.type || "text"}
                        value={formData[field.name] || ""}
                        required={field.required}
                        onChange={(event) =>
                            handleChange(
                                field.name,
                                event.target.value
                            )
                        }
                    />

                </div>

            ))}


            {error && (
                <div className="academic-form-error">
                    {error}
                </div>
            )}


            <div className="academic-form-buttons">

                <button
                    type="submit"
                    disabled={saving}
                >
                    {saving
                        ? "Saving..."
                        : record
                            ? "Update Record"
                            : "Create Record"}
                </button>


                <button
                    type="button"
                    className="cancel"
                    onClick={onCancel}
                >
                    Cancel
                </button>

            </div>

        </form>

    );

}
