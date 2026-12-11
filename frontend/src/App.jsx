
import { useState, useEffect } from "react";
import api from "./services/api";

function App() {
  // Login states
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");

  // Dashboard states
  const [triggers, setTriggers] = useState([]);
  const [templates, setTemplates] = useState([]);

  const [loggedIn, setLoggedIn] = useState(
    Boolean(localStorage.getItem("authToken"))
  );

  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  // Template editing states
  const [editingTemplateId, setEditingTemplateId] = useState(null);
  const [savingTemplate, setSavingTemplate] = useState(false);
  
  const [testUserId, setTestUserId] = useState("");
  const [sendingTemplateId, setSendingTemplateId] = useState(null);
  const [testMessage, setTestMessage] = useState("");
  const [logs, setLogs] = useState([]);
  const [loadingLogs, setLoadingLogs] = useState(false);
  const [showLogs, setShowLogs] = useState(false);

  const [editForm, setEditForm] = useState({
    subject: "",
    title: "",
    body: "",
  });

  // Load notification triggers
  const loadTriggers = async () => {
    try {
      const response = await api.get("triggers/");
      const data = response.data.results || response.data;

      setTriggers(Array.isArray(data) ? data : []);
    } catch (err) {
      console.error("Triggers API Error:", err);
      setError("Unable to load triggers.");
    }
  };

  // Load notification templates
  const loadTemplates = async () => {
    try {
      const response = await api.get("templates/");
      console.log("Templates API Response:", response.data);

      const data = response.data.results || response.data;
      setTemplates(Array.isArray(data) ? data : []);
    } catch (err) {
      console.error(
        "Templates API Error:",
        err.response?.data || err
      );

      setError("Unable to load notification templates.");
    }
  };

// Load notification logs
const loadLogs = async () => {
  try {
    setLoadingLogs(true);

    const response = await api.get("logs/");
    const data = response.data.results || response.data;

    setLogs(Array.isArray(data) ? data : []);
  } catch (err) {
    console.error(
      "Notification Logs API Error:",
      err.response?.data || err
    );

    setError("Unable to load notification logs.");
  } finally {
    setLoadingLogs(false);
  }
};

  // Load dashboard data after login
  useEffect(() => {
    if (loggedIn) {
      loadTriggers();
      loadTemplates();
	  loadLogs();
    }
  }, [loggedIn]);

  // Login
  const handleLogin = async (e) => {
    e.preventDefault();

    setError("");
    setLoading(true);

    try {
      const response = await api.post("api/auth/login/", {
        username,
        password,
      });

      localStorage.setItem("authToken", response.data.token);

      setLoggedIn(true);
      setPassword("");
    } catch (err) {
      console.error("Login Error:", err.response?.data || err);

      setError(
        err.response?.data?.error ||
        "Login failed. Please check username and password."
      );
    } finally {
      setLoading(false);
    }
  };

  // Logout
  const handleLogout = async () => {
    try {
      await api.post("api/auth/logout/");
    } catch (err) {
      console.error("Logout API Error:", err);
    } finally {
      localStorage.removeItem("authToken");

      setLoggedIn(false);
      setTriggers([]);
      setTemplates([]);
      setUsername("");
      setPassword("");
      setError("");
      setEditingTemplateId(null);
	  setLogs([]);
    }
  };

  // Toggle template ON/OFF
  const handleToggleTemplate = async (template) => {
    try {
      setError("");

      const newStatus = !template.is_enabled;

      await api.patch(`templates/${template.id}/`, {
        is_enabled: newStatus,
      });

      setTemplates((previousTemplates) =>
        previousTemplates.map((item) =>
          item.id === template.id
            ? { ...item, is_enabled: newStatus }
            : item
        )
      );
    } catch (err) {
      console.error(
        "Template Toggle Error:",
        err.response?.data || err
      );

      setError("Unable to update template status.");
    }
  };

  // Open template for editing
  const handleEditTemplate = (template) => {
    setError("");
    setEditingTemplateId(template.id);

    setEditForm({
      subject: template.subject || "",
      title: template.title || "",
      body: template.body || "",
    });
  };

  // Save updated template
  const handleSaveTemplate = async (templateId) => {
    try {
      setError("");
      setSavingTemplate(true);

      const response = await api.patch(
        `templates/${templateId}/`,
        {
          subject: editForm.subject,
          title: editForm.title,
          body: editForm.body,
        }
      );

      setTemplates((previousTemplates) =>
        previousTemplates.map((item) =>
          item.id === templateId
            ? { ...item, ...response.data }
            : item
        )
      );

      setEditingTemplateId(null);

      setEditForm({
        subject: "",
        title: "",
        body: "",
      });
    } catch (err) {
      console.error(
        "Template Update Error:",
        err.response?.data || err
      );

      setError("Unable to save template. Please try again.");
    } finally {
      setSavingTemplate(false);
    }
  };

  // Cancel editing
  const handleCancelEdit = () => {
    setEditingTemplateId(null);

    setEditForm({
      subject: "",
      title: "",
      body: "",
    });

    setError("");
  };
  
  // Send test notification
const handleTestSend = async (templateId) => {
  if (!testUserId || Number(testUserId) <= 0) {
    setError("Please enter a valid User ID.");
    return;
  }

  try {
    setError("");
    setTestMessage("");
    setSendingTemplateId(templateId);

    const response = await api.post(
      `templates/${templateId}/test-send/`,
      {
        user_id: Number(testUserId),
      }
    );

    setTestMessage(
      response.data.message || "Test notification request completed."
    );
  } catch (err) {
    console.error(
      "Test Send Error:",
      err.response?.data || err
    );

    setError(
      err.response?.data?.error ||
      err.response?.data?.message ||
      "Unable to send test notification."
    );
  } finally {
    setSendingTemplateId(null);
  }
};

  return (
    <div
      style={{
        padding: "30px",
        fontFamily: "Arial, sans-serif",
      }}
    >
      {!loggedIn ? (
        // LOGIN PAGE
        <>
          <h1>Notification System</h1>
          <h2>Admin Login</h2>

          <form onSubmit={handleLogin}>
            <div>
              <input
                type="text"
                placeholder="Username"
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                required
              />
            </div>

            <br />

            <div>
              <input
                type="password"
                placeholder="Password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                required
              />
            </div>

            <br />

            <button type="submit" disabled={loading}>
              {loading ? "Logging in..." : "Login"}
            </button>
          </form>

          {error && (
            <p style={{ color: "red" }}>{error}</p>
          )}
        </>
      ) : (
        // ADMIN DASHBOARD
        <>
          <h1>Notification Admin Dashboard</h1>

          <button onClick={handleLogout}>
            Logout
          </button>

          {error && (
            <p style={{ color: "red" }}>{error}</p>
          )}

          <hr />

          {/* NOTIFICATION TRIGGERS */}
          <h2>Notification Triggers</h2>

          <table
            border="1"
            cellPadding="10"
            cellSpacing="0"
            style={{
              width: "100%",
              borderCollapse: "collapse",
            }}
          >
            <thead>
              <tr>
                <th>ID</th>
                <th>Name</th>
                <th>Event Key</th>
                <th>Status</th>
              </tr>
            </thead>

            <tbody>
              {triggers.map((trigger) => (
                <tr key={trigger.id}>
                  <td>{trigger.id}</td>
                  <td>{trigger.name}</td>
                  <td>{trigger.event_key}</td>
                  <td>
                    {trigger.is_active ? "Active" : "Inactive"}
                  </td>
                </tr>
              ))}

              {triggers.length === 0 && (
                <tr>
                  <td colSpan="4">
                    No triggers found
                  </td>
                </tr>
              )}
            </tbody>
          </table>

          <hr />

          {/* NOTIFICATION TEMPLATES */}
          <h2>Notification Templates</h2>
		  
		  <div style={{ marginBottom: "15px" }}>
  <label>
    Test User ID:{" "}
    <input
      type="number"
      min="1"
      value={testUserId}
      onChange={(e) => setTestUserId(e.target.value)}
      placeholder="Enter recipient User ID"
    />
  </label>
</div>

{testMessage && (
  <p style={{ color: "green" }}>{testMessage}</p>
)}

          <table
            border="1"
            cellPadding="10"
            cellSpacing="0"
            style={{
              width: "100%",
              borderCollapse: "collapse",
            }}
          >
            <thead>
              <tr>
                <th>Template ID</th>
                <th>Trigger</th>
                <th>Channel</th>
                <th>Subject</th>
                <th>Title</th>
                <th>Body</th>
                <th>Enabled</th>
                <th>Action</th>
              </tr>
            </thead>

            <tbody>
              {templates.map((template) => (
                <tr key={template.id}>
                  <td>{template.id}</td>

                  <td>{template.trigger_name}</td>

                  <td>{template.channel}</td>

                  {/* SUBJECT */}
                  <td>
                    {editingTemplateId === template.id ? (
                      <input
                        type="text"
                        value={editForm.subject}
                        onChange={(e) =>
                          setEditForm({
                            ...editForm,
                            subject: e.target.value,
                          })
                        }
                      />
                    ) : (
                      template.subject || "-"
                    )}
                  </td>

                  {/* TITLE */}
                  <td>
                    {editingTemplateId === template.id ? (
                      <input
                        type="text"
                        value={editForm.title}
                        onChange={(e) =>
                          setEditForm({
                            ...editForm,
                            title: e.target.value,
                          })
                        }
                      />
                    ) : (
                      template.title || "-"
                    )}
                  </td>

                  {/* BODY */}
                  <td>
                    {editingTemplateId === template.id ? (
                      <textarea
                        value={editForm.body}
                        onChange={(e) =>
                          setEditForm({
                            ...editForm,
                            body: e.target.value,
                          })
                        }
                        rows="4"
                        cols="30"
                      />
                    ) : (
                      template.body
                    )}
                  </td>

                  {/* ENABLED STATUS */}
                  <td>
                    {template.is_enabled ? "ON" : "OFF"}
                  </td>

                  {/* ACTION BUTTONS */}
                  <td>
                    {editingTemplateId === template.id ? (
                      <>
                        <button
                          onClick={() =>
                            handleSaveTemplate(template.id)
                          }
                          disabled={savingTemplate}
                        >
                          {savingTemplate ? "Saving..." : "Save"}
                        </button>

                        <button
                          onClick={handleCancelEdit}
                          disabled={savingTemplate}
                        >
                          Cancel
                        </button>
                      </>
                    ) : (
                      <button
                        onClick={() =>
                          handleEditTemplate(template)
                        }
                      >
                        Edit
                      </button>
                    )}

                    <br />
                    <br />

                    <button
                      onClick={() =>
                        handleToggleTemplate(template)
                      }
                      disabled={
                        editingTemplateId === template.id
                      }
                    >
                      {template.is_enabled
                        ? "Turn OFF"
                        : "Turn ON"}
                    </button>
					
					<br />
<br />

<button
  onClick={() => handleTestSend(template.id)}
  disabled={sendingTemplateId !== null}
>
  {sendingTemplateId === template.id
    ? "Sending..."
    : "Test Send"}
</button>
                  </td>
                </tr>
              ))}

              {templates.length === 0 && (
                <tr>
                  <td colSpan="8">
                    No notification templates found
                  </td>
                </tr>
              )}
            </tbody>
          </table>
		  
		  <hr />
<div style={{ marginTop: "25px", marginBottom: "15px" }}>
  <button
    onClick={() => setShowLogs(!showLogs)}
    style={{
      padding: "8px 16px",
      cursor: "pointer",
      backgroundColor: "#2563eb",
      color: "white",
      border: "none",
      borderRadius: "5px",
    }}
  >
    {showLogs ? "Hide Logs" : "Show Logs"}
  </button>
</div>


{showLogs && (
  <div>
    

    <button onClick={loadLogs} disabled={loadingLogs}>
      {loadingLogs ? "Loading..." : "Refresh Logs"}
    </button>

    {/* Yahan apni existing Notification Logs table rakho */}
	<h2>Notification Logs</h2>



<br />

<table
  border="1"
  cellPadding="10"
  cellSpacing="0"
  style={{
    width: "100%",
    borderCollapse: "collapse",
  }}
>
  <thead>
    <tr>
      <th>Log ID</th>
      <th>User ID</th>
      <th>Trigger ID</th>
      <th>Channel</th>
      <th>Recipient</th>
      <th>Status</th>
      <th>Error</th>
      <th>Sent At</th>
      <th>Created At</th>
    </tr>
  </thead>

  <tbody>
    {logs.map((log) => (
      <tr key={log.id}>
        <td>{log.id}</td>
        <td>{log.user ?? "-"}</td>
        <td>{log.trigger ?? "-"}</td>
        <td>{log.channel}</td>
        <td>{log.recipient}</td>

        <td
          style={{
            color:
              log.status === "sent"
                ? "green"
                : log.status === "failed"
                ? "red"
                : "orange",
            fontWeight: "bold",
          }}
        >
          {log.status}
        </td>

        <td>{log.error_message || "-"}</td>

        <td>
          {log.sent_at
            ? new Date(log.sent_at).toLocaleString()
            : "-"}
        </td>

        <td>
          {log.created_at
            ? new Date(log.created_at).toLocaleString()
            : "-"}
        </td>
      </tr>
    ))}

    {logs.length === 0 && (
      <tr>
        <td colSpan="9">
          {loadingLogs
            ? "Loading notification logs..."
            : "No notification logs found"}
        </td>
      </tr>
    )}
  </tbody>
</table>

  </div>
)}

{/* NOTIFICATION LOGS */}


<p>Total Logs: {logs.length}</p>

          <p>
            Total Templates: {templates.length}
          </p>
        </>
      )}
    </div>
  );
}

export default App;
