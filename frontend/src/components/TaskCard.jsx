const PRIORITY_CLASS = { low: "priority-low", medium: "priority-medium", high: "priority-high" };
const STATUS_NEXT = { pending: "in_progress", in_progress: "done", done: null };
const STATUS_LABEL = { pending: "Pending", in_progress: "In Progress", done: "Done" };
const STATUS_BTN = { pending: "Start Task", in_progress: "Mark Done", done: null };

function isOverdue(task) {
  return task.due_date && task.status !== "done" && new Date(task.due_date) < new Date(new Date().toDateString());
}

const PRIORITY_ICON = { low: "fa-arrow-down", medium: "fa-minus", high: "fa-arrow-up" };
const CATEGORY_ICON = { work: "fa-briefcase", personal: "fa-user", urgent: "fa-fire", other: "fa-tag" };

export default function TaskCard({ task, onEdit, onDelete, onStatusChange }) {
  const next = STATUS_NEXT[task.status];
  const overdue = isOverdue(task);

  return (
    <div className={`task-card ${task.status === "done" ? "card-done" : ""} ${overdue ? "card-overdue" : ""}`}>
      <div className="card-top">
        <div className="card-badges">
          <span className={`priority-badge ${PRIORITY_CLASS[task.priority]}`}>
            <i className={`fa-solid ${PRIORITY_ICON[task.priority]} mr-1`}></i> {task.priority}
          </span>
          <span className="category-badge">
            <i className={`fa-solid ${CATEGORY_ICON[task.category] || "fa-tag"} mr-1`}></i> {task.category}
          </span>
        </div>
        <span className={`status-chip status-${task.status}`}>
          {task.status === "done" && <i className="fa-solid fa-circle-check mr-1 text-green"></i>}
          {task.status === "in_progress" && <i className="fa-solid fa-arrows-rotate mr-1"></i>}
          {STATUS_LABEL[task.status]}
        </span>
      </div>

      <h3 className="card-title">{task.title}</h3>

      {task.description && (
        <p className="card-desc">{task.description}</p>
      )}

      <div className="card-meta">
        {task.due_date && (
          <span className={`due-date ${overdue ? "overdue" : ""}`}>
            <i className={`fa-solid ${overdue ? "fa-calendar-xmark" : "fa-calendar-days"} mr-1`}></i>
            {overdue ? "Overdue" : "Due"} {new Date(task.due_date + "T00:00:00").toLocaleDateString("en-US", {
              month: "short", day: "numeric"
            })}
          </span>
        )}
      </div>

      <div className="card-actions">
        {next && (
          <button className="btn-advance" onClick={() => onStatusChange(next)}>
            <i className={`fa-solid ${task.status === "pending" ? "fa-bolt-lightning" : "fa-check-double"} mr-2`}></i>
            {STATUS_BTN[task.status]}
          </button>
        )}
        <button className="btn-ghost btn-sm" onClick={onEdit}>
          <i className="fa-solid fa-pen-to-square"></i>
        </button>
        <button className="btn-danger btn-sm" onClick={onDelete}>
          <i className="fa-solid fa-trash-can"></i>
        </button>
      </div>
    </div>
  );
}
