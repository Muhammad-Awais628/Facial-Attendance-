import { useEffect, useState } from "react";
import api from "../services/api";

export type Option = { id: number; label: string; department_id?: number; program_id?: number };

interface Props {
    kind: string;
    value: string;
    onChange: (value: string) => void;
    id?: string;
    required?: boolean;
    filter?: (option: Option) => boolean;
}

export default function LookupSelect({ kind, value, onChange, id, required, filter }: Props) {
    const [options, setOptions] = useState<Option[] | null>(null);
    const [failed, setFailed] = useState(false);

    useEffect(() => {
        api.get<Record<string, Option[]>>("/api/admin/academics/lookups")
            .then((response) => setOptions(response.data[kind] ?? []))
            .catch(() => setFailed(true));
    }, [kind]);

    const shown = (options ?? []).filter(filter ?? (() => true));
    const empty = failed
        ? "Could not load the list"
        : !options ? "Loading..." : shown.length ? "Select..." : "Nothing to choose yet. Fill the fields above or create one first.";

    return (
        <select id={id} value={value} required={required} onChange={(event) => onChange(event.target.value)}>
            <option value="">{empty}</option>
            {shown.map((option) => (
                <option key={option.id} value={option.id}>{option.label}</option>
            ))}
        </select>
    );
}