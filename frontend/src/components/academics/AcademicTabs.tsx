import "./AcademicTabs.css";

import type { AcademicModule } from "../../types/academics";

interface AcademicTabsProps {
  activeModule: AcademicModule;
  onChange: (module: AcademicModule) => void;
}

const tabs: { label: string; value: AcademicModule }[] = [
  { label: "Departments", value: "departments" },
  { label: "Academic Terms", value: "terms" },
  { label: "Programs", value: "programs" },
  { label: "Sections", value: "sections" },
  { label: "Courses", value: "courses" },
  { label: "Course Offerings", value: "offerings" },
  { label: "Enrollments", value: "enrollments" },
];

export default function AcademicTabs({
    activeModule,onChange
}:AcademicTabsProps) {
    return(
        <div className="academic-tabs">
            {tabs.map((tab)=>(
                <button
                    key={tab.value}
                    type="button"
                    className={`academic-tabs ${
                        activeModule===tab.value?"active":""
                    }`}
                    onClick={()=> onChange(tab.value)}>
                        {tab.label}
                </button>
            ))}
        </div>
    )
}