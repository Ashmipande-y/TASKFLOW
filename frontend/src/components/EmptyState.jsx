export default function EmptyState({ onNew }) {
  return (
    <div className="empty-state">
      <div className="empty-icon">
        <i className="fa-solid fa-circle-check fa-3x text-green"></i>
      </div>
      <h2 className="empty-title">All caught up!</h2>
      <p className="empty-sub">No tasks found. Relax, or create a new one to keep the momentum going.</p>
      <button className="btn-primary" onClick={onNew}>
        <i className="fa-solid fa-plus mr-2"></i> New Task
      </button>
    </div>
  );
}
