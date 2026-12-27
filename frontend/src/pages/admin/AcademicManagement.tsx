import { confirmDialog, toast } from "../../components/feedback/feedback";


import {
    useCallback,
    useEffect,
    useState
} from "react";

import "./AcademicManagement.css";

import AcademicTabs from "../../components/academics/AcademicTabs";
import AcademicTable from "../../components/academics/AcademicTable";
import AcademicForm from "../../components/academics/AcademicForm";

import { academicService } from "../../services/academicService";

import type {
    AcademicModule,
    AcademicRecord
} from "../../types/academics";


const moduleTitles: Record<AcademicModule, string> = {

    departments: "Departments",

    terms: "Academic Terms",

    programs: "Programs",

    sections: "Class Sections",

    courses: "Courses",

    offerings: "Course Offerings",

    enrollments: "Student Enrollments"

};


export default function AcademicManagement() {

    const [activeModule, setActiveModule] =
        useState<AcademicModule>("departments");


    const [records, setRecords] =
        useState<AcademicRecord[]>([]);


    const [loading, setLoading] = useState(false);

    const [showForm, setShowForm] = useState(false);


    const [editingRecord, setEditingRecord] =
        useState<Record<string, unknown> | null>(null);


    const [error, setError] = useState("");

    const [success, setSuccess] = useState("");


    const loadRecords = useCallback(async () => {

        setLoading(true);

        setError("");

        try {

            const result =
                await academicService.getAll<AcademicRecord>(
                    activeModule
                );

            setRecords(result);

        } catch (err) {

            setError(
                err instanceof Error
                    ? err.message
                    : "Failed to load academic records"
            );

        } finally {

            setLoading(false);

        }

    }, [activeModule]);


    useEffect(() => {

        loadRecords();

    }, [loadRecords]);


    function handleModuleChange(module: AcademicModule) {

        setActiveModule(module);

        setShowForm(false);

        setEditingRecord(null);

        setSuccess("");

        setError("");

    }


    function handleAdd() {

        setEditingRecord(null);

        setShowForm(true);

        setSuccess("");

    }


    function handleEdit(
        record: Record<string, unknown>
    ) {

        setEditingRecord(record);

        setShowForm(true);

        setSuccess("");

    }


    async function handleSave(
        data: Record<string, unknown>
    ) {

        if (
            editingRecord &&
            typeof editingRecord.id === "number"
        ) {

            await academicService.update(
                activeModule,
                editingRecord.id,
                data
            );

            setSuccess("Record updated successfully.");

        } else {

            await academicService.create(
                activeModule,
                data
            );

            setSuccess("Record created successfully.");

        }


        setShowForm(false);

        setEditingRecord(null);

        await loadRecords();

    }


    async function handleDelete(id: number) {

        const confirmed = await confirmDialog(
            "Are you sure you want to delete this academic record?",
            "Delete"
        );

        if (!confirmed) {
            return;
        }


        setError("");

        setSuccess("");


        try {

            await academicService.delete(
                activeModule,
                id
            );

            toast("Record deleted successfully.");


            await loadRecords();

        } catch (err) {

            setError(
                err instanceof Error
                    ? err.message
                    : "Failed to delete record"
            );

        }

    }


    return (

        <main className="academic-management-page">


            <header className="academic-management-header">

                <div>

                    <h1>Academic Management</h1>

                    <p>
                        Manage the academic structure of FaceAttend.
                    </p>

                </div>

            </header>


            <AcademicTabs
                activeModule={activeModule}
                onChange={handleModuleChange}
            />


            <section className="academic-management-content">


                <div className="academic-management-toolbar">

                    <h2>
                        {moduleTitles[activeModule]}
                    </h2>


                    <button
                        type="button"
                        onClick={handleAdd}
                    >
                        + Add New
                    </button>

                </div>


                {error && (

                    <div className="academic-message academic-message-error">
                        {error}
                    </div>

                )}


                {success && (

                    <div className="academic-message academic-message-success">
                        {success}
                    </div>

                )}


                {showForm && (

                    <AcademicForm
                        module={activeModule}
                        record={editingRecord}
                        onSubmit={handleSave}
                        onCancel={() => {

                            setShowForm(false);

                            setEditingRecord(null);

                        }}
                    />

                )}


                <AcademicTable
                    records={
                        records as unknown as Record<string, unknown>[]
                    }
                    loading={loading}
                    onEdit={handleEdit}
                    onDelete={handleDelete}
                />


            </section>

        </main>

    );

}
