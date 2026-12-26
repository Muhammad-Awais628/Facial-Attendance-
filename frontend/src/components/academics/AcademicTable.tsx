
import "./AcademicTable.css";


interface AcademicTableProps {

    records: Record<string, unknown>[];

    loading: boolean;

    onEdit: (record: Record<string, unknown>) => void;

    onDelete: (id: number) => void;

}


function formatValue(value: unknown): string {

    if (
        value === null ||
        value === undefined ||
        value === ""
    ) {
        return "-";
    }

    if (typeof value === "object") {
        return JSON.stringify(value);
    }

    return String(value);

}


export default function AcademicTable({

    records,
    loading,
    onEdit,
    onDelete

}: AcademicTableProps) {


    if (loading) {

        return (
            <div className="academic-loading">
                Loading records...
            </div>
        );

    }


    if (records.length === 0) {

        return (
            <div className="academic-empty">
                No records found.
            </div>
        );

    }


    const columns = Object.keys(records[0]).filter(
        (key) => key !== "id"
    );


    return (

        <div className="academic-table-wrapper">

            <table className="academic-table">

                <thead>

                    <tr>

                        <th>ID</th>

                        {columns.map((column) => (

                            <th key={column}>
                                {column.replaceAll("_", " ")}
                            </th>

                        ))}

                        <th>Actions</th>

                    </tr>

                </thead>


                <tbody>

                    {records.map((record) => (

                        <tr key={String(record.id)}>

                            <td>
                                {formatValue(record.id)}
                            </td>


                            {columns.map((column) => (

                                <td key={column}>
                                    {formatValue(record[column])}
                                </td>

                            ))}


                            <td>

                                <div className="academic-actions">

                                    <button
                                        type="button"
                                        className="academic-edit-button"
                                        onClick={() => onEdit(record)}
                                    >
                                        Edit
                                    </button>


                                    <button
                                        type="button"
                                        className="academic-delete-button"
                                        onClick={() =>
                                            onDelete(Number(record.id))
                                        }
                                    >
                                        Delete
                                    </button>

                                </div>

                            </td>

                        </tr>

                    ))}

                </tbody>

            </table>

        </div>

    );

}
