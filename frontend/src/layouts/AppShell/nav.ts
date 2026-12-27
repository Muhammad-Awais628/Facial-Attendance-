// One list drives the sidebar and the dashboard cards.
export const nav: Record<string, { to: string; label: string; hint: string }[]> = {
    student: [
        { to: "/student/face-registration", label: "Face enrollment", hint: "Register your face before your first verification." },
        { to: "/student/face-verification", label: "Verify and mark attendance", hint: "Confirm your identity during an active class session." },
        { to: "/student/attendance", label: "My attendance", hint: "See your percentage and records for each course." },
        { to: "/student/reports", label: "Reports", hint: "View your attendance reports." }
    ],
    teacher: [
        { to: "/teacher/attendance", label: "Manage attendance", hint: "Open class sessions and rosters, or mark students manually." },
        { to: "/teacher/reports", label: "Reports", hint: "Review attendance across your classes." }
    ],
    admin: [
        { to: "/admin/users", label: "Users", hint: "Create and manage student and teacher accounts." },
        { to: "/admin/academic-management", label: "Academics", hint: "Departments, programs, courses and sections." },
        { to: "/admin/timetable", label: "Timetable", hint: "Schedule classes and exceptions." },
        { to: "/admin/manual-attendance-review", label: "Manual review", hint: "Check manually marked attendance." },
        { to: "/admin/reports", label: "Reports", hint: "Review attendance reports." }
    ]
};
