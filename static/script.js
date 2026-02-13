// Jira Quality Checker - JavaScript

class JiraQualityChecker {
  constructor() {
    this.lastApiResponse = null;
    this.allIssuesData = new Map(); // Store all issue data by issue key
    this.init();
  }

  init() {
    this.loadProjects();
    this.bindEvents();
  }

  bindEvents() {
    // Project selection change
    document.getElementById("projectSelect").addEventListener("change", (e) => {
      const projectKey = e.target.value;
      if (projectKey) {
        this.loadSprints(projectKey);
        this.loadUsers(projectKey);
      } else {
        this.resetSprints();
        this.resetUsers();
      }
    });

    // Form submission
    document.getElementById("filterForm").addEventListener("submit", (e) => {
      e.preventDefault();
      this.checkQuality();
    });

    // Download buttons
    document.getElementById("downloadCsv").addEventListener("click", (e) => {
      e.preventDefault();
      this.downloadReport("csv");
    });

    document.getElementById("downloadJson").addEventListener("click", (e) => {
      e.preventDefault();
      this.downloadReport("json");
    });
  }

  async loadProjects() {
    try {
      const response = await fetch("/api/projects");
      const data = await response.json();

      const select = document.getElementById("projectSelect");
      select.innerHTML = '<option value="">All Projects</option>';

      if (data.success && data.projects) {
        data.projects.forEach((project) => {
          const option = document.createElement("option");
          option.value = project.key;
          option.textContent = `${project.key} - ${project.name}`;
          select.appendChild(option);
        });
      }
    } catch (error) {
      console.error("Error loading projects:", error);
      this.showError("Failed to load projects");
    }
  }

  async loadSprints(projectKey) {
    try {
      const response = await fetch(`/api/sprints/${projectKey}`);
      const data = await response.json();

      const select = document.getElementById("sprintSelect");
      select.innerHTML = '<option value="">All Sprints</option>';
      select.disabled = false;

      if (data.success && data.sprints) {
        data.sprints.forEach((sprint) => {
          const option = document.createElement("option");
          option.value = sprint.id;
          option.textContent = `${sprint.name} (${sprint.state})`;
          select.appendChild(option);
        });
      }
    } catch (error) {
      console.error("Error loading sprints:", error);
    }
  }

  async loadUsers(projectKey) {
    try {
      console.log(`Loading users for project: ${projectKey}`);
      const response = await fetch(`/api/users/${projectKey}`);
      const data = await response.json();

      console.log("Users API response:", data);

      const select = document.getElementById("userSelect");
      select.innerHTML = '<option value="">All Users</option>';
      select.disabled = false;

      if (data.success && data.users) {
        console.log(`Found ${data.users.length} users`);
        data.users.forEach((user) => {
          const option = document.createElement("option");
          option.value = user.name;
          option.textContent = `${user.name} (${user.email})`;
          select.appendChild(option);
        });
      } else {
        console.error("API error:", data.error || "Unknown error");
      }
    } catch (error) {
      console.error("Error loading users:", error);
    }
  }

  resetSprints() {
    const select = document.getElementById("sprintSelect");
    select.innerHTML = '<option value="">Select a project first</option>';
    select.disabled = true;
  }

  resetUsers() {
    const select = document.getElementById("userSelect");
    select.innerHTML = '<option value="">Select a project first</option>';
    select.disabled = true;
  }

  async checkQuality() {
    const projectKey = document.getElementById("projectSelect").value;
    const sprintId = document.getElementById("sprintSelect").value;
    const username = document.getElementById("userSelect").value;
    const limit = document.getElementById("limitInput").value;
    const startDate = document.getElementById("startDateInput").value;
    const endDate = document.getElementById("endDateInput").value;
    const reviewToggle = document.getElementById("reviewTasksToggle");
    const showReviewTasks = reviewToggle ? reviewToggle.checked : false;

    // Show loading
    this.showLoading();

    try {
      const params = new URLSearchParams();
      if (projectKey) params.append("project", projectKey);
      if (sprintId) params.append("sprint", sprintId);
      if (username) params.append("username", username);
      if (limit) params.append("limit", limit);
      if (startDate) params.append("start_date", startDate);
      if (endDate) params.append("end_date", endDate);
      if (showReviewTasks) params.append("review_mode", "true");

      const response = await fetch(`/api/check-quality?${params}`);
      const data = await response.json();

      if (data.success) {
        console.log("API Response:", data);

        // Store the API response for downloads
        this.lastApiResponse = data;

        let reports = data.reports || [];

        // If reports is a single object, convert to array
        if (reports && !Array.isArray(reports)) {
          reports = [reports];
        }

        console.log("Final reports array:", reports);

        if (reports.length > 0) {
          this.displayResults(reports);
          this.updateStats(reports);
        } else {
          this.showError("No reports found");
        }
      } else {
        this.showError(data.error || "Failed to check quality");
      }
    } catch (error) {
      console.error("Error checking quality:", error);
      this.showError("Network error occurred");
    }
  }

  displayResults(reports) {
    const container = document.getElementById("userReports");
    container.innerHTML = "";

    // Create a summary section showing all logs in date range
    const allLogs = [];
    reports.forEach((report) => {
      if (report.all_logs && Array.isArray(report.all_logs)) {
        allLogs.push(...report.all_logs);
      }
    });

    if (allLogs.length > 0) {
      const logsCard = this.createLogsCard(allLogs);
      container.appendChild(logsCard);
    }

    reports.forEach((report) => {
      const userCard = this.createUserCard(report);
      container.appendChild(userCard);
    });

    // Show results
    document.getElementById("welcomeDiv").style.display = "none";
    document.getElementById("loadingDiv").style.display = "none";
    document.getElementById("errorDiv").style.display = "none";
    document.getElementById("resultsDiv").style.display = "block";
  }

  createLogsCard(logs) {
    const card = document.createElement("div");
    card.className = "card mb-3";
    card.innerHTML = `
      <div class="card-header">
        <h5 class="mb-0">
          <i class="fas fa-list me-2"></i>
          All Logs in Date Range
        </h5>
      </div>
      <div class="card-body">
        <div class="table-responsive">
          <table class="table table-sm">
            <thead>
              <tr>
                <th>Issue</th>
                <th>Author</th>
                <th>Time Spent</th>
                <th>Date</th>
                <th>Comment</th>
              </tr>
            </thead>
            <tbody>
              ${logs
                .map(
                  (log) => `
                <tr>
                  <td><strong>${log.issue_key || "N/A"}</strong></td>
                  <td>${log.author || "Unknown"}</td>
                  <td><span class="badge bg-info">${log.time_spent || "0m"}</span></td>
                  <td>${log.started ? new Date(log.started).toLocaleDateString() : "N/A"}</td>
                  <td><small>${log.comment ? log.comment.substring(0, 50) + (log.comment.length > 50 ? "..." : "") : "<em>No comment</em>"}</small></td>
                </tr>
              `,
                )
                .join("")}
            </tbody>
          </table>
        </div>
        <div class="mt-2">
          <strong>Total logs in range:</strong> <span class="badge bg-primary">${logs.length}</span>
        </div>
      </div>
    `;
    return card;
  }

  createUserCard(report) {
    const card = document.createElement("div");
    card.className = "card mb-3";

    const qualityClass = this.getQualityClass(report.overall_quality_score);

    card.innerHTML = `
      <div class="card-header d-flex justify-content-between align-items-center">
        <h5 class="mb-0">
          <div class="user-avatar me-2">${report.username
            .charAt(0)
            .toUpperCase()}</div>
          ${report.username}
        </h5>
        <span class="badge ${qualityClass} fs-6">${report.overall_quality_score.toFixed(
          1,
        )}%</span>
      </div>
      <div class="card-body">
        <div class="row mb-3">
          <div class="col-md-3">
            <div class="text-center">
              <div class="h4 text-primary mb-0">${report.total_issues}</div>
              <small class="text-muted">Total Issues</small>
            </div>
          </div>
          <div class="col-md-3">
            <div class="text-center">
              <div class="h4 text-warning mb-0">${
                report.issues_with_problems
              }</div>
              <small class="text-muted">With Problems</small>
            </div>
          </div>
          <div class="col-md-3">
            <div class="text-center">
              <div class="h4 text-success mb-0">${
                report.total_issues - report.issues_with_problems
              }</div>
              <small class="text-muted">Complete</small>
            </div>
          </div>
          <div class="col-md-3">
            <div class="text-center">
              <div class="h4 text-info mb-0">${
                report.total_time_spent_formatted
              }</div>
              <small class="text-muted">Time Spent</small>
            </div>
          </div>
        </div>
        
        <!-- Backlog completion for selected date range (if available) -->
        ${
          report.backlog_completed && report.backlog_completed.length
            ? `
          <div class="mt-2 mb-2">
            <strong>Backlog completed in range:</strong>
            <span class="badge bg-success ms-2">${report.backlog_completed.length}</span>
            <small class="text-muted ms-2">(${report.backlog_completed.join(", ")})</small>
          </div>
        `
            : ""
        }
        
        <!-- Backlog completion percentage -->
        ${
          report.backlog_completion_percentage !== undefined
            ? `
          <div class="mb-3">
            <strong>Completion Rate:</strong>
            <div class="progress mt-2" style="height: 25px;">
              <div class="progress-bar ${report.backlog_completion_percentage >= 70 ? "bg-success" : report.backlog_completion_percentage >= 40 ? "bg-warning" : "bg-danger"}"
                   role="progressbar"
                   style="width: ${report.backlog_completion_percentage}%"
                   aria-valuenow="${report.backlog_completion_percentage}"
                   aria-valuemin="0"
                   aria-valuemax="100">
                <strong>${report.backlog_completion_percentage.toFixed(1)}%</strong>
              </div>
            </div>
            <small class="text-muted">${report.backlog_completed ? report.backlog_completed.length : 0} / ${report.total_issues} tasks completed</small>
          </div>
        `
            : ""
        }

        ${this.createIssuesTable(report.all_issues)}
      </div>
    `;

    return card;
  }

  createIssuesTable(issues) {
    if (!issues || issues.length === 0) {
      return '<p class="text-muted">No issues found</p>';
    }

    let tableHTML = `
      <div class="table-responsive">
        <table class="table table-hover">
          <thead>
            <tr>
              <th>Issue</th>
              <th>Summary</th>
              <th>Status</th>
              <th>Quality</th>
              <th>Time</th>
              <th>Problems</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
    `;

    issues.forEach((issue) => {
      // Store issue data for modal
      this.allIssuesData.set(issue.issue_key, issue);

      const qualityClass = this.getQualityClass(issue.quality_score);
      const statusIcon = this.getStatusIcon(issue.quality_score);
      const statusBadge = this.getStatusBadge(issue.status);

      // Format problems list
      let problemsText = "";
      if (issue.issues_found && Array.isArray(issue.issues_found)) {
        problemsText =
          issue.issues_found.length > 0
            ? issue.issues_found.slice(0, 2).join("<br>") +
              (issue.issues_found.length > 2 ? "<br>..." : "")
            : '<span class="text-success">✓ Complete</span>';
      } else if (typeof issue.issues_found === "string") {
        problemsText =
          issue.issues_found || '<span class="text-success">✓ Complete</span>';
      } else {
        problemsText =
          issue.quality_score === 100
            ? '<span class="text-success">✓ Complete</span>'
            : '<span class="text-warning">Check details</span>';
      }

      tableHTML += `
        <tr>
          <td>
            <span class="issue-key">${issue.issue_key}</span>
          </td>
          <td>
            <div class="issue-summary">${issue.issue_summary}</div>
          </td>
          <td>
            ${statusBadge}
          </td>
          <td>
            <span class="badge ${qualityClass}">${issue.quality_score.toFixed(
              0,
            )}%</span>
          </td>
          <td>
            <span class="time-badge">${issue.total_time_spent_formatted}</span>
          </td>
          <td>
            <div class="small">${problemsText}</div>
          </td>
          <td>
            <button class="btn btn-sm btn-outline-primary me-1" onclick="app.showIssueDetails('${
              issue.issue_key
            }')">
              <i class="fas fa-eye"></i>
            </button>
            <button class="btn btn-sm btn-outline-secondary" onclick="app.showReviewers('${issue.issue_key}')" title="Show reviewers">
              <i class="fas fa-user-check"></i>
            </button>
          </td>
        </tr>
      `;
    });

    tableHTML += `
          </tbody>
        </table>
      </div>
    `;

    return tableHTML;
  }

  getQualityClass(score) {
    if (score >= 90) return "bg-success";
    if (score >= 70) return "bg-warning";
    return "bg-danger";
  }

  getStatusIcon(score) {
    if (score >= 90) return { class: "status-complete", icon: "✓" };
    if (score >= 70) return { class: "status-warning", icon: "⚠" };
    return { class: "status-error", icon: "✗" };
  }

  getStatusBadge(status) {
    const statusMap = {
      Done: '<span class="badge bg-success">Done</span>',
      "In Progress": '<span class="badge bg-primary">In Progress</span>',
      "In Review": '<span class="badge bg-warning">In Review</span>',
      "To Do": '<span class="badge bg-secondary">To Do</span>',
      Closed: '<span class="badge bg-dark">Closed</span>',
      Resolved: '<span class="badge bg-info">Resolved</span>',
      Open: '<span class="badge bg-light text-dark">Open</span>',
    };

    return (
      statusMap[status] ||
      `<span class="badge bg-light text-dark">${status}</span>`
    );
  }

  updateStats(reports) {
    const totalIssues = reports.reduce((sum, r) => sum + r.total_issues, 0);
    const problemIssues = reports.reduce(
      (sum, r) => sum + r.issues_with_problems,
      0,
    );
    const avgQuality =
      reports.length > 0
        ? reports.reduce((sum, r) => sum + r.overall_quality_score, 0) /
          reports.length
        : 0;
    const totalTime = reports.reduce((sum, r) => sum + r.total_time_spent, 0);

    document.getElementById("totalIssues").textContent = totalIssues;
    document.getElementById("problemIssues").textContent = problemIssues;
    document.getElementById("qualityScore").textContent =
      avgQuality.toFixed(1) + "%";
    document.getElementById("totalTime").textContent =
      this.formatTime(totalTime);

    document.getElementById("statsCard").style.display = "block";
  }

  formatTime(seconds) {
    const hours = Math.floor(seconds / 3600);
    const minutes = Math.floor((seconds % 3600) / 60);

    if (hours > 0) {
      return `${hours}h ${minutes}m`;
    }
    return `${minutes}m`;
  }

  showIssueDetails(issueKey) {
    const issue = this.allIssuesData.get(issueKey);

    if (!issue) {
      alert("Issue data not found. Please refresh and try again.");
      return;
    }

    const modal = new bootstrap.Modal(document.getElementById("issueModal"));
    document.getElementById("issueModalTitle").textContent =
      `${issueKey}: ${issue.issue_summary}`;

    // Build detailed issue information
    const modalContent = this.buildIssueModalContent(issue);
    document.getElementById("issueModalBody").innerHTML = modalContent;

    modal.show();
  }

  showReviewers(issueKey) {
    const issue = this.allIssuesData.get(issueKey);
    if (!issue) {
      alert("Issue data not available");
      return;
    }

    const reviewers = issue.reviewers || [];
    const content = reviewers.length
      ? `<p><strong>Reviewers:</strong> ${reviewers.join(", ")}</p>`
      : "<p><em>No reviewers assigned for this issue.</em></p>";

    const modal = new bootstrap.Modal(document.getElementById("issueModal"));
    document.getElementById("issueModalTitle").textContent =
      `${issueKey} — Reviewers`;
    document.getElementById("issueModalBody").innerHTML = content;
    modal.show();
  }

  buildIssueModalContent(issue) {
    const statusBadge = this.getStatusBadge(issue.status);
    const qualityClass = this.getQualityClass(issue.quality_score);

    // Build problems list
    let problemsList = "";
    if (issue.issues_found && issue.issues_found.length > 0) {
      problemsList = issue.issues_found
        .map(
          (problem) =>
            `<li class="text-danger"><i class="fas fa-exclamation-triangle me-2"></i>${problem}</li>`,
        )
        .join("");
    } else {
      problemsList =
        '<li class="text-success"><i class="fas fa-check-circle me-2"></i>No issues found - Task is complete!</li>';
    }

    // Build worklogs table
    let worklogsTable = "";
    if (issue.worklogs && issue.worklogs.length > 0) {
      worklogsTable = `
        <div class="table-responsive">
          <table class="table table-sm">
            <thead>
              <tr>
                <th>Author</th>
                <th>Time Spent</th>
                <th>Date</th>
                <th>Comment</th>
              </tr>
            </thead>
            <tbody>
              ${issue.worklogs
                .map(
                  (worklog) => `
                <tr>
                  <td><strong>${worklog.author}</strong></td>
                  <td><span class="badge bg-info">${
                    worklog.time_spent
                  }</span></td>
                  <td>${new Date(worklog.started).toLocaleDateString()}</td>
                  <td>${worklog.comment || "<em>No comment</em>"}</td>
                </tr>
              `,
                )
                .join("")}
            </tbody>
          </table>
        </div>
      `;
    } else {
      worklogsTable = '<p class="text-muted">No work logs found</p>';
    }

    // Build comments table
    let commentsTable = "";
    if (issue.comments && issue.comments.length > 0) {
      commentsTable = `
        <div class="comments-list">
          ${issue.comments
            .map(
              (comment) => `
            <div class="card mb-2">
              <div class="card-body py-2">
                <div class="d-flex justify-content-between align-items-start mb-2">
                  <strong>${comment.author}</strong>
                  <small class="text-muted">${new Date(
                    comment.created,
                  ).toLocaleString()}</small>
                </div>
                <p class="mb-0">${comment.body}</p>
              </div>
            </div>
          `,
            )
            .join("")}
        </div>
      `;
    } else {
      commentsTable = '<p class="text-muted">No comments found</p>';
    }

    return `
      <div class="row mb-3">
        <div class="col-md-3">
          <strong>Status:</strong><br>
          ${statusBadge}
        </div>
        <div class="col-md-3">
          <strong>Quality Score:</strong><br>
          <span class="badge ${qualityClass} fs-6">${issue.quality_score.toFixed(
            1,
          )}%</span>
        </div>
        <div class="col-md-3">
          <strong>Assignee:</strong><br>
          ${issue.assignee || "<em>Unassigned</em>"}
        </div>
        <div class="col-md-3">
          <strong>Reviewers:</strong><br>
          ${issue.reviewers && issue.reviewers.length ? issue.reviewers.join(", ") : "<em>Not assigned</em>"}
        </div>
        <div class="col-md-3">
          <strong>Total Time:</strong><br>
          <span class="badge bg-secondary">${
            issue.total_time_spent_formatted
          }</span>
        </div>
      </div>

      <div class="row mb-3">
        <div class="col-md-6">
          <strong>Created:</strong> ${new Date(issue.created).toLocaleString()}
        </div>
        <div class="col-md-6">
          <strong>Updated:</strong> ${new Date(issue.updated).toLocaleString()}
        </div>
      </div>

      <div class="mb-4">
        <h6><i class="fas fa-exclamation-circle me-2"></i>Quality Issues</h6>
        <ul class="list-unstyled">
          ${problemsList}
        </ul>
      </div>

      <div class="mb-4">
        <h6><i class="fas fa-clock me-2"></i>Work Logs</h6>
        ${worklogsTable}
      </div>

      <div class="mb-4">
        <h6><i class="fas fa-comments me-2"></i>Comments</h6>
        ${commentsTable}
      </div>
    `;
  }

  downloadReport(format) {
    // Get the latest file names from the last API response
    if (!this.lastApiResponse || !this.lastApiResponse.files) {
      alert(
        "No files available for download. Please run a quality check first.",
      );
      return;
    }

    const fileName = this.lastApiResponse.files[format];
    if (!fileName) {
      alert(`No ${format.toUpperCase()} file available.`);
      return;
    }

    const downloadUrl = `/api/download/${fileName}`;

    const link = document.createElement("a");
    link.href = downloadUrl;
    link.download = fileName;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  }

  showLoading() {
    document.getElementById("welcomeDiv").style.display = "none";
    document.getElementById("resultsDiv").style.display = "none";
    document.getElementById("errorDiv").style.display = "none";
    document.getElementById("loadingDiv").style.display = "block";
  }

  showError(message) {
    document.getElementById("errorMessage").textContent = message;
    document.getElementById("welcomeDiv").style.display = "none";
    document.getElementById("resultsDiv").style.display = "none";
    document.getElementById("loadingDiv").style.display = "none";
    document.getElementById("errorDiv").style.display = "block";
  }
}

// Initialize the app when DOM is loaded
document.addEventListener("DOMContentLoaded", () => {
  window.app = new JiraQualityChecker();
});
