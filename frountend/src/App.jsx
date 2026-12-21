import "./App.css";

import React, { useEffect, useState } from "react";

const API = "http://127.0.0.1:8000/api";

const modules = {
  students: {
    title: "Students",
    fields: ["name", "email", "age", "resume", "profile_photo"]
  },
  employees: {
    title: "Employees",
    fields: ["name", "email", "age", "department", "resume", "profile_photo"]
  },
  departments: {
    title: "Departments",
    fields: ["name"]
  },
  products: {
    title: "Products",
    fields: ["name", "price","image"]
  }
};

function App() {
  const [page, setPage] = useState("dashboard");
  const [data, setData] = useState({
    students: [],
    employees: [],
    departments: [],
    products: []
  });

  const [form, setForm] = useState({});
  const [editId, setEditId] = useState(null);
  const [showForm, setShowForm] = useState(false);
  const [search, setSearch] = useState("");
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState("");
  const [settings, setSettings] = useState({
    appName: "PR PROJECT",
    darkMode: false
  });
  const [loggedOut, setLoggedOut] = useState(false);

  // GET ALL PAGES FROM DJANGO API
  async function fetchAll(url) {
    let results = [];
    let next = url;

    while (next) {
      const response = await fetch(next);

      if (!response.ok) {
        throw new Error("API loading failed: " + response.status);
      }

      const result = await response.json();

      if (Array.isArray(result)) {
        results = results.concat(result);
        next = null;
      } else {
        results = results.concat(result.results || []);
        next = result.next;
      }
    }

    return results;
  }

  // LOAD ALL DATA
  
  async function loadData() {
    setLoading(true);

    try {
      const [students, employees, departments, products] =
        await Promise.all([
          fetchAll(`${API}/students/`),
          fetchAll(`${API}/employees/`),
          fetchAll(`${API}/departments/`),
          fetchAll(`${API}/products/`)
        ]);

      setData({
        students,
        employees,
        departments,
        products
      });
    } catch (error) {
      setMessage(error.message);
    }

    setLoading(false);
  }

  useEffect(() => {
    loadData();
  }, []);

  // OPEN ADD FORM
  function addRecord() {
    setForm({});
    setEditId(null);
    setShowForm(true);
  }

  // OPEN EDIT FORM
  function editRecord(item) {
    setForm(item);
    setEditId(item.id);
    setShowForm(true);
  }

  // INPUT CHANGE
  function handleChange(e) {
    const { name, value, files } = e.target;

    setForm(prev => ({
      ...prev,
      [name]: files ? files[0] : value
    }));
  }

  // ADD OR UPDATE
  async function saveRecord(e) {
    e.preventDefault();

    const body = new FormData();

    modules[page].fields.forEach(field => {
      const value = form[field];

      if (value !== undefined && value !== null && value !== "") {
        body.append(field, value);
      }
    });

    const url = editId
      ? `${API}/${page}/${editId}/`
      : `${API}/${page}/`;

    try {
      const response = await fetch(url, {
        method: editId ? "PATCH" : "POST",
        body
      });

      if (!response.ok) {
        const error = await response.json();
        throw new Error(JSON.stringify(error));
      }

      setShowForm(false);
      setForm({});
      setEditId(null);
      setMessage(editId ? "Record updated successfully" : "Record added successfully");

      await loadData();
    } catch (error) {
      setMessage("Save failed: " + error.message);
    }
  }

  // DELETE
  async function deleteRecord(id) {
    if (!window.confirm("Are you sure you want to delete this record?")) {
      return;
    }

    try {
      const response = await fetch(`${API}/${page}/${id}/`, {
        method: "DELETE"
      });

      if (!response.ok) {
        throw new Error("Delete failed");
      }

      setMessage("Record deleted successfully");
      await loadData();
    } catch (error) {
      setMessage(error.message);
    }
  }

  // SETTINGS SAVE
  function saveSettings(e) {
    e.preventDefault();
    localStorage.setItem("prSettings", JSON.stringify(settings));
    setMessage("Settings saved successfully");
  }

  // LOGOUT
  async function logout() {
    if (!window.confirm("Do you want to logout?")) return;

    // Try the existing Django logout API.
    // Clear the browser-side session data afterwards.
    try {
      await fetch(`${API}/logout/`, {
        method: "POST",
        credentials: "include"
      });
    } catch (error) {
      console.log("Logout API:", error);
    }

    localStorage.removeItem("token");
    sessionStorage.clear();
    setLoggedOut(true);
  }

  const currentData = data[page] || [];

  const filteredData = currentData.filter(item =>
    Object.values(item).some(value =>
      String(value ?? "").toLowerCase().includes(search.toLowerCase())
    )
  );

  if (loggedOut) {
    return (
      <div className="vh-100 d-flex justify-content-center align-items-center bg-light">
        <div className="card shadow p-5 text-center">
          <h2>PR PROJECT</h2>
          <h4 className="text-success">Logged Out</h4>
          <p>You have left the dashboard.</p>
          <button
            className="btn btn-primary"
            onClick={() => setLoggedOut(false)}
          >
            Return to Dashboard
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className={settings.darkMode ? "app-shell dark-mode" : "app-shell"}>

      {/* SIDEBAR */}
      <aside className="sidebar">
        <h3 className="brand">{settings.appName}</h3>
        <p className="menu-label">MAIN MENU</p>

        <button
          className={page === "dashboard" ? "menu active" : "menu"}
          onClick={() => { setPage("dashboard"); setSearch(""); }}
        >
          🏠 Dashboard
        </button>

        {Object.keys(modules).map(key => (
          <button
            key={key}
            className={page === key ? "menu active" : "menu"}
            onClick={() => { setPage(key); setSearch(""); }}
          >
            {key === "students" && "🎓"}
            {key === "employees" && "👨‍💼"}
            {key === "departments" && "🏢"}
            {key === "products" && "🛍️"}
            {" "}{modules[key].title}
          </button>
        ))}

        <p className="menu-label mt-4">PROJECT</p>

        <button
          className={page === "settings" ? "menu active" : "menu"}
          onClick={() => setPage("settings")}
        >
          ⚙️ Settings
        </button>

        <button className="menu logout" onClick={logout}>
          🔒 Logout
        </button>
      </aside>

      {/* MAIN CONTENT */}
      <main className="main-content">

        <header className="topbar">
          <h5>{settings.appName}</h5>
          <span>Administrator</span>
        </header>

        <div className="container-fluid p-4">

          {message && (
            <div className="alert alert-info alert-dismissible">
              {message}
              <button
                className="btn-close"
                onClick={() => setMessage("")}
              />
            </div>
          )}

          {loading && (
            <div className="alert alert-secondary">Loading data...</div>
          )}

          {/* DASHBOARD */}
          {page === "dashboard" && (
            <>
              <h2 className="mb-4">Welcome to Admin Dashboard</h2>

              <div className="row g-3">
                {Object.keys(modules).map((key, index) => {
                  const colors = [
                    "primary", "success", "warning", "danger"
                  ];

                  return (
                    <div className="col-xl-3 col-md-6" key={key}>
                      <div
                        className={`card stat-card bg-${colors[index]} text-white`}
                        onClick={() => setPage(key)}
                      >
                        <div className="card-body">
                          <h5>{modules[key].title}</h5>
                          <h1>{data[key].length}</h1>
                          <p className="mb-0">Total {modules[key].title}</p>
                        </div>
                      </div>
                    </div>
                  );
                })}
              </div>

              <div className="card shadow-sm mt-4">
                <div className="card-header bg-white">
                  <h4 className="mb-0">Recent Student Records</h4>
                </div>

                <div className="table-responsive">
                  <table className="table table-hover mb-0">
                    <thead>
                      <tr>
                        <th>ID</th>
                        <th>Name</th>
                        <th>Email</th>
                        <th>Age</th>
                      </tr>
                    </thead>
                    <tbody>
                      {data.students.slice(0, 5).map(student => (
                        <tr key={student.id}>
                          <td>{student.id}</td>
                          <td>{student.name}</td>
                          <td>{student.email}</td>
                          <td>{student.age}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            </>
          )}

          {/* SETTINGS */}
          {page === "settings" && (
            <div className="card shadow-sm p-4">
              <h3>⚙️ Settings</h3>
              <form onSubmit={saveSettings}>
                <label className="form-label mt-3">Project Name</label>
                <input
                  className="form-control"
                  value={settings.appName}
                  onChange={e =>
                    setSettings({ ...settings, appName: e.target.value })
                  }
                />

                <div className="form-check mt-4">
                  <input
                    type="checkbox"
                    className="form-check-input"
                    checked={settings.darkMode}
                    onChange={e =>
                      setSettings({ ...settings, darkMode: e.target.checked })
                    }
                  />
                  <label className="form-check-label">Dark Mode</label>
                </div>

                <button className="btn btn-primary mt-4">
                  Save Settings
                </button>
              </form>
            </div>
          )}

          {/* CRUD MODULES */}
          {modules[page] && (
            <>
              <div className="d-flex justify-content-between align-items-center flex-wrap gap-2 mb-4">
                <h2>{modules[page].title} Management</h2>

                <button className="btn btn-primary" onClick={addRecord}>
                  + Add {modules[page].title}
                </button>
              </div>

              <div className="card shadow-sm">
                <div className="card-body">
                  <input
                    className="form-control mb-3"
                    placeholder={`Search ${modules[page].title}...`}
                    value={search}
                    onChange={e => setSearch(e.target.value)}
                  />

                  <div className="table-responsive">
                    <table className="table table-bordered table-hover align-middle">
                      <thead className="table-dark">
                        <tr>
                          <th>ID</th>
                          {modules[page].fields.map(field => (
                            <th key={field}>{field.replace("_", " ")}</th>
                          ))}
                          <th>Actions</th>
                        </tr>
                      </thead>

                      <tbody>
                        {filteredData.map(item => (
                          <tr key={item.id}>
                            <td>{item.id}</td>

                            {modules[page].fields.map(field => (
                              <td key={field}>
                                {field === "profile_photo" || field === "image" ? (
                                  item[field] ? (
                                    <img
                                      src={item[field]}
                                      alt=""
                                      width="55"
                                      height="45"
                                      style={{ objectFit: "cover" }}
                                    />
                                  ) : "-"
                                ) : field === "resume" ? (
                                  item.resume ? (
                                    <a href={item.resume} target="_blank" rel="noreferrer">
                                      View Resume
                                    </a>
                                  ) : "-"
                                ) : field === "department" ? (
                                  item.department_name || item.department || "-"
                                ) : (
                                  item[field] ?? "-"
                                )}
                              </td>
                            ))}

                            <td>
                              <button
                                className="btn btn-sm btn-warning me-2 mb-1"
                                onClick={() => editRecord(item)}
                              >
                                Edit
                              </button>

                              <button
                                className="btn btn-sm btn-danger mb-1"
                                onClick={() => deleteRecord(item.id)}
                              >
                                Delete
                              </button>
                            </td>
                          </tr>
                        ))}

                        {filteredData.length === 0 && (
                          <tr>
                            <td
                              colSpan={modules[page].fields.length + 2}
                              className="text-center"
                            >
                              No records found
                            </td>
                          </tr>
                        )}
                      </tbody>
                    </table>
                  </div>
                  <p className="text-muted">
                    Showing {filteredData.length} records
                  </p>
                </div>
              </div>
            </>
          )}

        </div>
      </main>

      {/* ADD / EDIT FORM */}
      {showForm && modules[page] && (
        <div className="modal-backdrop-custom">
          <div className="form-modal card shadow-lg">
            <div className="card-header d-flex justify-content-between">
              <h4>{editId ? "Edit" : "Add"} {modules[page].title}</h4>
              <button
                className="btn-close"
                onClick={() => setShowForm(false)}
              />
            </div>

            <form onSubmit={saveRecord}>
              <div className="card-body">
                {modules[page].fields.map(field => (
                  <div className="mb-3" key={field}>
                    <label className="form-label text-capitalize">
                      {field.replace("_", " ")}
                    </label>

                    {field === "profile_photo" || field === "image" || field === "resume" ? (
                      <input
                        className="form-control"
                        type="file"
                        name={field}
                        onChange={handleChange}
                      />
                    ) : field === "department" ? (
                      <select
                        className="form-select"
                        name="department"
                        value={form.department ?? ""}
                        onChange={handleChange}
                        required
                      >
                        <option value="">Select Department</option>
                        {data.departments.map(dept => (
                          <option key={dept.id} value={dept.id}>
                            {dept.name}
                          </option>
                        ))}
                      </select>
                    ) : (
                      <input
                        className="form-control"
                        type={field === "age" ? "number" : "text"}
                        name={field}
                        value={form[field] ?? ""}
                        onChange={handleChange}
                        required={field === "name"}
                      />
                    )}
                  </div>
                ))}
              </div>

              <div className="card-footer d-flex justify-content-end gap-2">
                <button
                  type="button"
                  className="btn btn-secondary"
                  onClick={() => setShowForm(false)}
                >
                  Cancel
                </button>

                <button type="submit" className="btn btn-success">
                  {editId ? "Update" : "Save"}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

    </div>
  );
}

export default App;

