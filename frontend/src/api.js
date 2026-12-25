// In dev, default to local backend. In production builds, default to same-origin
// (works when the backend serves the frontend, or set VITE_API_URL for split deploys).
const API_URL =
  import.meta.env.VITE_API_URL || (import.meta.env.DEV ? "http://127.0.0.1:8000" : "");

function authHeaders(json = true) {
  const token = sessionStorage.getItem("studyai_token");
  const headers = {};
  if (json) headers["Content-Type"] = "application/json";
  if (token) headers.Authorization = `Bearer ${token}`;
  return headers;
}

async function request(path, options = {}) {
  const response = await fetch(`${API_URL}${path}`, options);
  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    const detail = data.detail;
    const message = Array.isArray(detail)
      ? detail.map((item) => item.msg).join(", ")
      : detail || "Request failed";
    throw new Error(message);
  }
  return data;
}

export async function registerStudent(fullName, email, password) {
  return request("/api/auth/register", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      full_name: fullName,
      email,
      password,
    }),
  });
}

export async function loginStudent(email, password) {
  const data = await request("/api/auth/login", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password }),
  });
  sessionStorage.setItem("studyai_token", data.access_token);
  return data;
}

export async function getStudentProfile() {
  const token = sessionStorage.getItem("studyai_token");
  if (!token) throw new Error("Please login first");
  try {
    return await request("/api/auth/me", { headers: authHeaders() });
  } catch (error) {
    sessionStorage.removeItem("studyai_token");
    throw error;
  }
}

export function logoutStudent() {
  sessionStorage.removeItem("studyai_token");
}

export function getDashboard() {
  return request("/api/dashboard", { headers: authHeaders() });
}

export function getTasks() {
  return request("/api/tasks", { headers: authHeaders() });
}

export function createTask(task) {
  return request("/api/tasks", {
    method: "POST",
    headers: authHeaders(),
    body: JSON.stringify(task),
  });
}

export function updateTask(id, changes) {
  return request(`/api/tasks/${id}`, {
    method: "PATCH",
    headers: authHeaders(),
    body: JSON.stringify(changes),
  });
}

export function deleteTask(id) {
  return request(`/api/tasks/${id}`, {
    method: "DELETE",
    headers: authHeaders(),
  });
}

export function getNotes() {
  return request("/api/notes", { headers: authHeaders() });
}

export function createNote(note) {
  return request("/api/notes", {
    method: "POST",
    headers: authHeaders(),
    body: JSON.stringify(note),
  });
}

export function updateNote(id, note) {
  return request(`/api/notes/${id}`, {
    method: "PUT",
    headers: authHeaders(),
    body: JSON.stringify(note),
  });
}

export function deleteNote(id) {
  return request(`/api/notes/${id}`, {
    method: "DELETE",
    headers: authHeaders(),
  });
}

export function getMaterials() {
  return request("/api/materials", { headers: authHeaders() });
}

export function uploadMaterial(title, file) {
  const body = new FormData();
  body.append("title", title);
  body.append("file", file);
  return request("/api/materials/upload", {
    method: "POST",
    headers: authHeaders(false),
    body,
  });
}

export function getTutorMessages() {
  return request("/api/tutor/messages", { headers: authHeaders() });
}

export function askTutor(message) {
  return request("/api/tutor", {
    method: "POST",
    headers: authHeaders(),
    body: JSON.stringify({ message }),
  });
}

export function createQuiz(topic) {
  return request("/api/quizzes", {
    method: "POST",
    headers: authHeaders(),
    body: JSON.stringify({ topic }),
  });
}

export function submitQuiz(id, answers) {
  return request(`/api/quizzes/${id}/submit`, {
    method: "POST",
    headers: authHeaders(),
    body: JSON.stringify({ answers }),
  });
}
