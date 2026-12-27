import { useEffect, useState } from "react";

import "./AcademicForm.css";
import LookupSelect from "../LookupSelect";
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
  placeholder?: string;
  hint?: string;
  pattern?: string;
  lookup?: string;
  options?: string[];
};

const fields: Record<AcademicModule, FieldConfig[]> = {
  departments: [
    {
      name: "department_name",
      placeholder: "Faculty of Information Technology",
      label: "Department Name",
      required: true,
    },
    {
      name: "department_code",
      placeholder: "FOIT",
      pattern: "[A-Za-z]{2,10}",
      hint: "2 to 10 letters, e.g. FOIT",
      label: "Department Code",
      required: true,
    },
  ],

  terms: [
    {
      name: "term_name",
      placeholder: "Fall 2026",
      pattern: "(Fall|Spring|Summer) 20[0-9]{2}",
      hint: "Fall, Spring or Summer, then the year",
      label: "Term Name",
      required: true,
    },
    {
      name: "start_date",
      label: "Start Date",
      type: "date",
      required: true,
    },
    {
      name: "end_date",
      label: "End Date",
      type: "date",
      required: true,
    },
    {
      name: "status",
      options: ["upcoming", "active", "completed"],
      label: "Status",
      required: true,
    },
  ],

  programs: [
    {
      name: "program_name",
      placeholder: "BS Software Engineering",
      label: "Program Name",
      required: true,
    },
    {
      name: "program_code",
      placeholder: "BSSE",
      pattern: "[A-Za-z]{2,10}",
      hint: "2 to 10 letters, e.g. BSSE",
      label: "Program Code",
      required: true,
    },
    {
      name: "department_id",
      lookup: "departments",
      label: "Department",
      numeric: true,
      required: true,
    },
    {
      name: "duration_years",
      placeholder: "4",
      hint: "Whole years",
      label: "Duration in Years",
      numeric: true,
    },
  ],

  sections: [
    {
      name: "section_name",
      placeholder: "BSSE-4A",
      pattern: "[A-Za-z]{2,6}-[0-9]{1,2}[A-Za-z]",
      hint: "Program, dash, semester, section letter: BSSE-4A",
      label: "Section Name",
      required: true,
    },
    {
      name: "program_id",
      lookup: "programs",
      label: "Program",
      numeric: true,
      required: true,
    },
    {
      name: "semester_number",
      placeholder: "4",
      hint: "1 to 8",
      label: "Semester Number",
      numeric: true,
      required: true,
    },
    {
      name: "academic_term_id",
      lookup: "terms",
      label: "Academic Term",
      numeric: true,
    },
  ],

  courses: [
    {
      name: "course_code",
      placeholder: "CS101",
      pattern: "[A-Za-z]{2,5}-?[0-9]{3,4}",
      hint: "Letters then 3 or 4 digits: CS101 or CSCS-1103",
      label: "Course Code",
      required: true,
    },
    {
      name: "course_name",
      placeholder: "Programming Fundamentals",
      label: "Course Name",
      required: true,
    },
    {
      name: "credit_hours",
      placeholder: "3",
      hint: "Whole number",
      label: "Credit Hours",
      numeric: true,
      required: true,
    },
    {
      name: "department_id",
      lookup: "departments",
      label: "Department",
      numeric: true,
    },
    {
      name: "description",
      placeholder: "Optional short description",
      label: "Description",
    },
  ],

  offerings: [
    {
      name: "course_id",
      lookup: "courses",
      label: "Course",
      numeric: true,
      required: true,
    },
    {
      name: "teacher_id",
      lookup: "teachers",
      label: "Teacher",
      numeric: true,
      required: true,
    },
    {
      name: "section_id",
      lookup: "sections",
      label: "Section",
      numeric: true,
      required: true,
    },
    {
      name: "academic_term_id",
      lookup: "terms",
      label: "Academic Term",
      numeric: true,
      required: true,
    },
    {
      name: "classroom",
      placeholder: "Room C-204",
      label: "Classroom",
    },
    {
      name: "schedule",
      placeholder: '{"day":"Monday","start":"08:00","end":"09:00"}',
      hint: "Optional. Leave empty if you use the Timetable page.",
      label: "Schedule (JSON)",
      json: true,
    },
    {
      name: "attendance_threshold",
      placeholder: "75",
      hint: "0 to 100",
      label: "Attendance Threshold (%)",
      numeric: true,
      required: true,
    },
  ],

  enrollments: [
    {
      name: "student_id",
      lookup: "students",
      label: "Student",
      numeric: true,
      required: true,
    },
    {
      name: "course_offering_id",
      lookup: "offerings",
      label: "Course Offering",
      numeric: true,
      required: true,
    },
    {
      name: "status",
      options: ["active", "dropped", "completed"],
      label: "Status",
      required: true,
    },
  ],
};

export default function AcademicForm({
  module,
  record,
  onSubmit,
  onCancel,
}: AcademicFormProps) {
  const [formData, setFormData] = useState<Record<string, string>>({});

  const [saving, setSaving] = useState(false);

  const [error, setError] = useState("");

  useEffect(() => {
    const initial: Record<string, string> = {};

    fields[module].forEach((field) => {
      const value = record?.[field.name];

      if (field.json && value && typeof value === "object") {
        initial[field.name] = JSON.stringify(value);
      } else {
        initial[field.name] =
          value === null || value === undefined ? "" : String(value);
      }
    });

    setFormData(initial);
    setError("");
  }, [module, record]);

  function handleChange(name: string, value: string) {
    setFormData((previous) => ({
      ...previous,
      [name]: value,
    }));
  }

  async function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();

    setSaving(true);
    setError("");

    try {
      const payload: Record<string, unknown> = {};

      for (const field of fields[module]) {
        const value = formData[field.name]?.trim() ?? "";

        if (value === "") {
          if (field.required) {
            throw new Error(`${field.label} is required`);
          }

          payload[field.name] = null;
          continue;
        }

        if (field.numeric) {
          const numberValue = Number(value);

          if (!Number.isFinite(numberValue)) {
            throw new Error(`${field.label} must be a valid number`);
          }

          payload[field.name] = numberValue;
        } else if (field.json) {
          try {
            payload[field.name] = JSON.parse(value);
          } catch {
            throw new Error(`${field.label} must contain valid JSON`);
          }
        } else {
          payload[field.name] = value;
        }
      }

      await onSubmit(payload);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unable to save record");
    } finally {
      setSaving(false);
    }
  }

  return (
    <form className="academic-form" onSubmit={handleSubmit}>
      <h3>{record ? "Edit Academic Record" : "Add Academic Record"}</h3>

      {fields[module].map((field) => (
        <div className="academic-form-field" key={field.name}>
          <label htmlFor={field.name}>{field.label}</label>

          {field.lookup ? (
            <LookupSelect
              id={field.name}
              kind={field.lookup}
              value={formData[field.name] || ""}
              required={field.required}
              onChange={(value) => handleChange(field.name, value)}
            />
          ) : field.options ? (
            <select
              id={field.name}
              value={formData[field.name] || ""}
              required={field.required}
              onChange={(event) => handleChange(field.name, event.target.value)}
            >
              <option value="">Select...</option>
              {field.options.map((option) => (
                <option key={option}>{option}</option>
              ))}
            </select>
          ) : (
            <input
              id={field.name}
              type={field.type || "text"}
              value={formData[field.name] || ""}
              required={field.required}
              placeholder={field.placeholder}
              pattern={field.pattern}
              title={field.hint}
              onChange={(event) => handleChange(field.name, event.target.value)}
            />
          )}
          {field.hint && <small>{field.hint}</small>}
        </div>
      ))}

      {error && <div className="academic-form-error">{error}</div>}

      <div className="academic-form-buttons">
        <button type="submit" disabled={saving}>
          {saving ? "Saving..." : record ? "Update Record" : "Create Record"}
        </button>

        <button type="button" className="cancel" onClick={onCancel}>
          Cancel
        </button>
      </div>
    </form>
  );
}
