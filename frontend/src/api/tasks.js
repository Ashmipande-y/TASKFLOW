const BASE = import.meta.env.VITE_API_URL || "http://localhost:5001/api";

async function request(path, options = {}) {
  const res = await fetch(`${BASE}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  const data = await res.json();
  if (!res.ok) {
    const err = new Error(data.message || "Request failed");
    err.code = data.error;
    throw err;
  }
  return data;
}

export const api = {
  getTasks: (filters = {}) => {
    const params = new URLSearchParams(filters).toString();
    return request(`/tasks${params ? "?" + params : ""}`);
  },
  getTask: (id) => request(`/tasks/${id}`),
  createTask: (body) => request("/tasks", { method: "POST", body: JSON.stringify(body) }),
  updateTask: (id, body) => request(`/tasks/${id}`, { method: "PATCH", body: JSON.stringify(body) }),
  deleteTask: (id) => request(`/tasks/${id}`, { method: "DELETE" }),
};
