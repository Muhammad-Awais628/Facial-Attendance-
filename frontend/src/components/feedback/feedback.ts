import "./feedback.css";

export function toast(message: string, type: "success" | "error" = "success") {
    const item = document.createElement("div");
    item.className = `toast toast-${type}`;
    item.setAttribute("role", type === "error" ? "alert" : "status");
    item.textContent = message;
    document.body.appendChild(item);
    window.setTimeout(() => item.remove(), 4000);
}

function openDialog(title: string, confirmLabel: string, initial?: string) {
    return new Promise<string | null>((resolve) => {
        const dialog = document.createElement("dialog");
        dialog.className = "app-dialog";
        dialog.innerHTML = `<form method="dialog">
            <h3></h3>
            <input hidden aria-label="New value" />
            <div>
                <button type="button" value="cancel">Cancel</button>
                <button type="submit" value="ok"></button>
            </div>
        </form>`;
        const input = dialog.querySelector("input")!;
        const [cancel, ok] = dialog.querySelectorAll("button");
        dialog.querySelector("h3")!.textContent = title;
        ok.textContent = confirmLabel;
        if (initial !== undefined) {
            input.hidden = false;
            input.required = true;
            input.value = initial;
        }
        cancel.onclick = () => dialog.close("cancel");
        dialog.onclose = () => {
            resolve(dialog.returnValue === "ok" ? input.value : null);
            dialog.remove();
        };
        document.body.appendChild(dialog);
        dialog.showModal();
    });
}

export async function confirmDialog(title: string, confirmLabel = "Confirm") {
    return (await openDialog(title, confirmLabel)) !== null;
}

export function askText(title: string, initial: string) {
    return openDialog(title, "Save", initial);
}