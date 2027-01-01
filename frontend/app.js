const API_URL = "/api/tasks";
const STATS_URL = "/api/stats";

const taskForm = document.getElementById("task-form");
const formHeading = document.getElementById("form-heading");
const titleInput = document.getElementById("task-title");
const descriptionInput = document.getElementById("task-description");
const prioritySelect = document.getElementById("task-priority");
const submitBtn = document.getElementById("submit-btn");
const cancelEditBtn = document.getElementById("cancel-edit-btn");
const taskList = document.getElementById("task-list");
const emptyState = document.getElementById("empty-state");
const taskCount = document.getElementById("task-count");
const statusMessage = document.getElementById("status-message");

const searchInput = document.getElementById("search-input");
const filterStatus = document.getElementById("filter-status");
const filterPriority = document.getElementById("filter-priority");
const clearFiltersBtn = document.getElementById("clear-filters-btn");

let editingTaskId = null;

function showStatus(message, type = "success") {
  statusMessage.textContent = message;
  statusMessage.className = `status-message status-${type}`;
  setTimeout(() => {
    statusMessage.classList.add("hidden");
  }, 3000);
}

function resetForm() {
  editingTaskId = null;
  taskForm.reset();
  prioritySelect.value = "medium";
  formHeading.textContent = "Add a New Task";
  submitBtn.textContent = "Add Task";
  cancelEditBtn.classList.add("hidden");
}

function startEdit(task) {
  editingTaskId = task.id;
  titleInput.value = task.title;
  descriptionInput.value = task.description;
  prioritySelect.value = task.priority;
  formHeading.textContent = `Edit Task #${task.id}`;
  submitBtn.textContent = "Save Changes";
  cancelEditBtn.classList.remove("hidden");
  titleInput.focus();
}

function hasActiveFilters() {
  return (
    searchInput.value.trim() !== "" ||
    filterStatus.value !== "all" ||
    filterPriority.value !== "all"
  );
}

function buildTasksUrl() {
  const params = new URLSearchParams();
  const query = searchInput.value.trim();

  if (query) params.set("q", query);
  if (filterStatus.value === "active") params.set("completed", "false");
  if (filterStatus.value === "completed") params.set("completed", "true");
  if (filterPriority.value !== "all") params.set("priority", filterPriority.value);

  const qs = params.toString();
  return qs ? `${API_URL}?${qs}` : API_URL;
}

async function fetchTasks() {
  try {
    const [tasksRes, statsRes] = await Promise.all([
      fetch(buildTasksUrl()),
      fetch(STATS_URL),
    ]);
    if (!tasksRes.ok || !statsRes.ok) throw new Error("Failed to load tasks.");

    const [tasks, stats] = await Promise.all([tasksRes.json(), statsRes.json()]);
    renderTasks(tasks, stats);
  } catch (err) {
    showStatus(err.message, "error");
  }
}

function renderTasks(tasks, stats) {
  taskList.innerHTML = "";
  taskCount.textContent = `${tasks.length} shown · ${stats.completed}/${stats.total} completed`;

  emptyState.textContent = hasActiveFilters()
    ? "No tasks match your current filters."
    : "No tasks yet. Add your first task above.";
  emptyState.classList.toggle("hidden", tasks.length > 0);

  tasks.forEach((task) => {
    const li = document.createElement("li");
    li.className = `task-item${task.completed ? " completed" : ""}`;

    const mainDiv = document.createElement("div");
    mainDiv.className = "task-main";

    const checkbox = document.createElement("input");
    checkbox.type = "checkbox";
    checkbox.className = "task-checkbox";
    checkbox.checked = task.completed;
    checkbox.addEventListener("change", () => toggleComplete(task));

    const contentDiv = document.createElement("div");
    contentDiv.className = "task-content";

    const titleRow = document.createElement("div");
    titleRow.className = "task-title-row";

    const titleSpan = document.createElement("span");
    titleSpan.className = "task-title";
    titleSpan.textContent = task.title;

    const badge = document.createElement("span");
    badge.className = `badge badge-${task.priority}`;
    badge.textContent = task.priority;

    titleRow.appendChild(titleSpan);
    titleRow.appendChild(badge);
    contentDiv.appendChild(titleRow);

    if (task.description) {
      const descP = document.createElement("p");
      descP.className = "task-desc";
      descP.textContent = task.description;
      contentDiv.appendChild(descP);
    }

    mainDiv.appendChild(checkbox);
    mainDiv.appendChild(contentDiv);

    const actionsDiv = document.createElement("div");
    actionsDiv.className = "task-actions";

    const editBtn = document.createElement("button");
    editBtn.type = "button";
    editBtn.className = "btn btn-secondary btn-small";
    editBtn.textContent = "Edit";
    editBtn.addEventListener("click", () => startEdit(task));

    const deleteBtn = document.createElement("button");
    deleteBtn.type = "button";
    deleteBtn.className = "btn btn-danger btn-small";
    deleteBtn.textContent = "Delete";
    deleteBtn.addEventListener("click", () => deleteTask(task.id));

    actionsDiv.appendChild(editBtn);
    actionsDiv.appendChild(deleteBtn);

    li.appendChild(mainDiv);
    li.appendChild(actionsDiv);
    taskList.appendChild(li);
  });
}

async function toggleComplete(task) {
  try {
    const response = await fetch(`${API_URL}/${task.id}`, {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ completed: !task.completed }),
    });
    if (!response.ok) throw new Error("Failed to update task status.");
    await fetchTasks();
  } catch (err) {
    showStatus(err.message, "error");
  }
}

async function deleteTask(id) {
  try {
    const response = await fetch(`${API_URL}/${id}`, { method: "DELETE" });
    if (!response.ok) throw new Error("Failed to delete task.");
    if (editingTaskId === id) resetForm();
    showStatus("Task deleted.");
    await fetchTasks();
  } catch (err) {
    showStatus(err.message, "error");
  }
}

taskForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const payload = {
    title: titleInput.value.trim(),
    description: descriptionInput.value.trim(),
    priority: prioritySelect.value,
  };

  if (!payload.title) {
    showStatus("Please enter a task title.", "error");
    return;
  }

  try {
    const isEditing = editingTaskId !== null;
    const url = isEditing ? `${API_URL}/${editingTaskId}` : API_URL;
    const method = isEditing ? "PUT" : "POST";

    const response = await fetch(url, {
      method,
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });

    if (!response.ok) throw new Error("Failed to save task.");
    resetForm();
    showStatus(isEditing ? "Task updated." : "Task added.");
    await fetchTasks();
  } catch (err) {
    showStatus(err.message, "error");
  }
});

cancelEditBtn.addEventListener("click", resetForm);
searchInput.addEventListener("input", fetchTasks);
filterStatus.addEventListener("change", fetchTasks);
filterPriority.addEventListener("change", fetchTasks);
clearFiltersBtn.addEventListener("click", () => {
  searchInput.value = "";
  filterStatus.value = "all";
  filterPriority.value = "all";
  fetchTasks();
});

fetchTasks();
