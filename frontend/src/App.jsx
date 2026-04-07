import { useState } from "react";
import TaskList from "./pages/TaskList";
import CreateTask from "./pages/CreateTask";
import "./index.css";

export default function App() {
  const [page, setPage] = useState("list");
  const [editTask, setEditTask] = useState(null);
  const [refreshKey, setRefreshKey] = useState(0);

  const goToList = () => {
    setEditTask(null);
    setPage("list");
    setRefreshKey((k) => k + 1);
  };

  const goToCreate = () => {
    setEditTask(null);
    setPage("create");
  };

  const goToEdit = (task) => {
    setEditTask(task);
    setPage("create");
  };

  return (
    <div className="app">
      <header className="header">
        <div className="header-inner">
          <button className="logo" onClick={goToList}>
            <span className="logo-mark">
              <i className="fa-solid fa-check-double"></i>
            </span>
            <span className="logo-text">TaskFlow</span>
          </button>
          <nav>
            <button
              className={`nav-btn ${page === "list" ? "active" : ""}`}
              onClick={goToList}
            >
              Tasks
            </button>
            <button className="btn-primary" onClick={goToCreate}>
              <i className="fa-solid fa-plus mr-2"></i> New Task
            </button>
          </nav>
        </div>
      </header>

      <main className="main">
        {page === "list" && (
          <TaskList key={refreshKey} onEdit={goToEdit} onNew={goToCreate} />
        )}
        {page === "create" && (
          <CreateTask editTask={editTask} onDone={goToList} onCancel={goToList} />
        )}
      </main>
    </div>
  );
}
