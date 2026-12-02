function escapeHtml(value) {
  if (value === null || value === undefined) return "";
  return String(value)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

function getApiBase() {
  const meta = document.querySelector('meta[name="api-base-url"]');
  return (meta ? meta.content : "http://127.0.0.1:8000/api").replace(/\/+$/, "");
}

function showBanner(message, type = "info") {
  const banner = document.getElementById("global-banner");
  if (!banner) return;
  banner.textContent = message;
  banner.className = `alert alert-${type}`;
}

function clearBanner() {
  const banner = document.getElementById("global-banner");
  if (!banner) return;
  banner.textContent = "";
  banner.className = "alert hidden";
}

function clearFieldErrors(form) {
  if (!form) return;
  form.querySelectorAll(".field-error").forEach((el) => {
    el.textContent = "";
  });
}

function applyBackendErrors(form, errorPayload) {
  clearFieldErrors(form);
  if (!errorPayload || typeof errorPayload !== "object") {
    showBanner("Request failed with an unexpected error.", "error");
    return;
  }

  const messages = [];
  Object.entries(errorPayload).forEach(([key, val]) => {
    const text = Array.isArray(val) ? val.join(" ") : String(val);
    const errorEl = form ? form.querySelector(`[data-error-for="${key}"]`) : null;
    if (errorEl) {
      errorEl.textContent = text;
    } else {
      messages.push(key === "detail" || key === "non_field_errors" ? text : `${key}: ${text}`);
    }
  });

  if (messages.length > 0) {
    showBanner(messages.join(" | "), "error");
  } else {
    showBanner("Please review the highlighted validation errors.", "error");
  }
}

async function apiRequest(path, options = {}) {
  const url = `${getApiBase()}${path.startsWith("/") ? path : `/${path}`}`;
  const fetchOptions = {
    method: options.method || "GET",
    headers: {
      Accept: "application/json",
      ...(options.body !== undefined ? { "Content-Type": "application/json" } : {}),
      ...(options.headers || {}),
    },
    ...(options.body !== undefined ? { body: JSON.stringify(options.body) } : {}),
  };

  let response;
  try {
    response = await fetch(url, fetchOptions);
  } catch (err) {
    throw {
      networkError: true,
      status: 0,
      data: { detail: "Unable to reach the backend API. Ensure the API server is running." },
    };
  }

  let data = null;
  const contentType = response.headers.get("content-type") || "";
  if (response.status !== 204 && contentType.includes("application/json")) {
    try {
      data = await response.json();
    } catch (_) {
      data = { detail: "Invalid JSON response received from API." };
    }
  }

  if (!response.ok) {
    throw {
      networkError: false,
      status: response.status,
      data: data || { detail: `Request failed with status ${response.status}.` },
    };
  }

  return data;
}

async function populateActiveDepartmentSelect(selectEl, selectedId = null, includeCurrentInactiveId = null) {
  if (!selectEl) return;
  const currentValue = selectedId !== null ? String(selectedId) : selectEl.value;
  selectEl.innerHTML = '<option value="">Loading departments...</option>';

  const activeDepts = await apiRequest("/departments/?is_active=true");
  let list = Array.isArray(activeDepts) ? activeDepts : [];

  if (includeCurrentInactiveId && !list.some((d) => String(d.id) === String(includeCurrentInactiveId))) {
    try {
      const currentDept = await apiRequest(`/departments/${includeCurrentInactiveId}/`);
      if (currentDept && currentDept.id) {
        list = [currentDept, ...list];
      }
    } catch (_) {
      // Ignore if department cannot be fetched
    }
  }

  selectEl.innerHTML = '<option value="">Select a department</option>';
  list.forEach((dept) => {
    const opt = document.createElement("option");
    opt.value = String(dept.id);
    const statusSuffix = dept.is_active ? "" : " (Inactive)";
    opt.textContent = `${dept.department_code} — ${dept.department_name}${statusSuffix}`;
    if (currentValue && String(dept.id) === currentValue) {
      opt.selected = true;
    }
    selectEl.appendChild(opt);
  });
}

function statusBadge(status) {
  const normalized = String(status || "").toLowerCase();
  if (normalized === "active") {
    return '<span class="badge badge-active">Active</span>';
  }
  if (normalized === "graduated") {
    return '<span class="badge badge-graduated">Graduated</span>';
  }
  return `<span class="badge badge-inactive">${escapeHtml(status || "Inactive")}</span>`;
}
