import { useState, useEffect } from "react";
import { api } from "../api/tasks";
import TaskCard from "../components/TaskCard";
import FilterBar from "../components/FilterBar";
import EmptyState from "../components/EmptyState";

export default function TaskList({ onEdit, onNew }) {
  const [tasks, setTasks] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [filters, setFilters] = useState({});

  // Memoize counts for the summary bar to avoid repeated filtering in JSX
  const stats = {
    pending: tasks.filter(t => t.status === 'pending').length,
    inProgress: tasks.filter(t => t.status === 'in_progress').length,
    done: tasks.filter(t => t.status === 'done').length
  };

  useEffect(() => {
    fetchTasks();
  }, [filters]);

  async function fetchTasks() {
    setLoading(true);
    setError(null);
    try {
      const data = await api.getTasks(filters);
      setTasks(data);
    } catch (e) {
      setError("Failed to load tasks.");
    } finally {
      setLoading(false);
    }
  }

  async function handleDelete(id) {
    if (!confirm("Delete this task?")) return;
    try {
      await api.deleteTask(id);
      setTasks((prev) => prev.filter((t) => t.id !== id));
    } catch (e) {
      alert("Could not delete task: " + e.message);
    }
  }

  async function handleStatusChange(task, newStatus) {
    try {
      const updated = await api.updateTask(task.id, { status: newStatus });
      setTasks((prev) => prev.map((t) => (t.id === task.id ? updated : t)));
    } catch (e) {
      alert(e.message);
    }
  }

  return (
    <div className="page">
      <div className="page-header">
        <h1 className="page-title">Tasks</h1>
        <span className="task-count">{tasks.length} task{tasks.length !== 1 ? "s" : ""}</span>
      </div>

      <div className="stats-grid">
        <div className="stat-card">
          <div className="stat-header">
            <span className="stat-label">Pending</span>
            <i className="fa-solid fa-clock-rotate-left text-muted"></i>
          </div>
          <span className="stat-value">{stats.pending}</span>
        </div>
        <div className="stat-card">
          <div className="stat-header">
            <span className="stat-label">In Progress</span>
            <i className="fa-solid fa-arrows-rotate blue"></i>
          </div>
          <span className="stat-value blue">{stats.inProgress}</span>
        </div>
        <div className="stat-card">
          <div className="stat-header">
            <span className="stat-label">Completed</span>
            <i className="fa-solid fa-circle-check green"></i>
          </div>
          <span className="stat-value green">{stats.done}</span>
        </div>
      </div>

      <FilterBar filters={filters} onChange={setFilters} />

      {loading && <div className="state-msg">Loading…</div>}
      {error && <div className="state-msg error">{error}</div>}

      {!loading && !error && tasks.length === 0 && (
        <EmptyState onNew={onNew} />
      )}

      {!loading && !error && tasks.length > 0 && (
        <div className="task-grid">
          {tasks.map((task) => (
            <TaskCard
              key={task.id}
              task={task}
              onEdit={() => onEdit(task)}
              onDelete={() => handleDelete(task.id)}
              onStatusChange={(s) => handleStatusChange(task, s)}
            />
          ))}
        </div>
      )}
    </div>
  );
}
