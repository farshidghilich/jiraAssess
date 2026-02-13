class JiraDashboard {
  constructor() {
    this.data = null;
    this.jiraUrl = "";
    this.init();
  }

  init() {
    this.loadProjects();
    this.bindEvents();
    this.fetchJiraUrl();
  }

  async fetchJiraUrl() {
    try {
      const response = await fetch("/api/config");
      const data = await response.json();
      if (data.jira_url) {
        this.jiraUrl = data.jira_url.replace(/\/$/, ""); // Remove trailing slash
      }
    } catch (error) {
      console.error("Error fetching Jira URL:", error);
    }
  }

  bindEvents() {
    document.getElementById("projectSelect").addEventListener("change", (e) => {
      if (e.target.value) {
        this.loadSprints(e.target.value);
        this.loadUsers(e.target.value);
      }
    });

    // Sprint/Date mutual exclusivity
    document.getElementById("sprintSelect").addEventListener("change", (e) => {
      const startDateInput = document.getElementById("startDateInput");
      const endDateInput = document.getElementById("endDateInput");
      if (e.target.value) {
        startDateInput.disabled = true;
        endDateInput.disabled = true;
        startDateInput.value = "";
        endDateInput.value = "";
      } else {
        startDateInput.disabled = false;
        endDateInput.disabled = false;
      }
    });

    document
      .getElementById("startDateInput")
      .addEventListener("change", (e) => {
        if (e.target.value) {
          document.getElementById("sprintSelect").disabled = true;
          document.getElementById("sprintSelect").value = "";
        }
      });

    document.getElementById("endDateInput").addEventListener("change", (e) => {
      if (e.target.value && !document.getElementById("startDateInput").value) {
        alert("Please select Start Date first");
        e.target.value = "";
      }
      if (document.getElementById("startDateInput").value) {
        document.getElementById("sprintSelect").disabled = true;
        document.getElementById("sprintSelect").value = "";
      }
    });

    // Review mode requires user selection
    document
      .getElementById("reviewTasksToggle")
      .addEventListener("change", (e) => {
        if (e.target.checked) {
          const username = document.getElementById("userSelect").value;
          if (!username) {
            alert("Please select a User before enabling Review Mode");
            e.target.checked = false;
          }
        }
      });

    // Export CSV button
    document.getElementById("exportBtn").addEventListener("click", () => {
      if (this.data && this.data.reports) {
        this.exportToCSV();
      } else {
        alert("Please generate a report first");
      }
    });

    document.getElementById("filterForm").addEventListener("submit", (e) => {
      e.preventDefault();
      this.generateDashboard();
    });
  }

  async loadProjects() {
    try {
      const response = await fetch("/api/projects");
      if (!response.ok) {
        throw new Error(`HTTP ${response.status}: ${response.statusText}`);
      }
      const data = await response.json();
      const select = document.getElementById("projectSelect");
      select.innerHTML = '<option value="">Select Project</option>';
      if (data.success && data.projects) {
        data.projects.forEach((p) => {
          const option = document.createElement("option");
          option.value = p.key;
          option.textContent = p.key;
          select.appendChild(option);
        });
      }
    } catch (error) {
      console.error("Error loading projects:", error);
      document.getElementById("projectSelect").innerHTML =
        '<option value="">Error loading projects</option>';
    }
  }

  async loadSprints(projectKey) {
    try {
      const response = await fetch(`/api/sprints/${projectKey}`);
      if (!response.ok) {
        throw new Error(`HTTP ${response.status}: ${response.statusText}`);
      }
      const data = await response.json();
      const select = document.getElementById("sprintSelect");
      select.innerHTML = '<option value="">All Sprints</option>';
      select.disabled = false;
      if (data.success && data.sprints) {
        data.sprints.forEach((s) => {
          const option = document.createElement("option");
          option.value = s.id;
          option.textContent = s.name;
          select.appendChild(option);
        });
      }
    } catch (error) {
      console.error("Error loading sprints:", error);
      document.getElementById("sprintSelect").innerHTML =
        '<option value="">Error loading sprints</option>';
    }
  }

  async loadUsers(projectKey) {
    try {
      const response = await fetch(`/api/users/${projectKey}`);
      if (!response.ok) {
        throw new Error(`HTTP ${response.status}: ${response.statusText}`);
      }
      const data = await response.json();
      const select = document.getElementById("userSelect");
      select.innerHTML = '<option value="">All Users</option>';
      select.disabled = false;
      if (data.success && data.users) {
        data.users.forEach((u) => {
          const option = document.createElement("option");
          option.value = u.name;
          option.textContent = u.name;
          select.appendChild(option);
        });
      }
    } catch (error) {
      console.error("Error loading users:", error);
      document.getElementById("userSelect").innerHTML =
        '<option value="">Error loading users</option>';
    }
  }

  async generateDashboard() {
    const projectKey = document.getElementById("projectSelect").value;
    const sprintId = document.getElementById("sprintSelect").value;
    const username = document.getElementById("userSelect").value;
    const startDate = document.getElementById("startDateInput").value;
    const endDate = document.getElementById("endDateInput").value;
    const showReviewTasks =
      document.getElementById("reviewTasksToggle").checked;

    // Validation
    if (!projectKey) {
      this.showError("Please select a Project");
      return;
    }

    if (!sprintId && !startDate && !endDate) {
      this.showError("Please select either a Sprint OR a Date Range");
      return;
    }

    if (startDate && !endDate) {
      this.showError("Please select both Start Date and End Date");
      return;
    }

    if (endDate && !startDate) {
      this.showError("Please select both Start Date and End Date");
      return;
    }

    if (showReviewTasks && !username) {
      this.showError("Please select a User to view review tasks");
      return;
    }

    this.showLoading();

    try {
      const params = new URLSearchParams();
      if (projectKey) params.append("project", projectKey);
      if (sprintId) params.append("sprint", sprintId);
      if (username) params.append("username", username);
      if (startDate) params.append("start_date", startDate);
      if (endDate) params.append("end_date", endDate);
      if (showReviewTasks) params.append("review_mode", "true");
      params.append("limit", "500");

      console.log("Fetching data with params:", params.toString());

      const response = await fetch(`/api/check-quality?${params}`);

      if (!response.ok) {
        const errorText = await response.text();
        console.error("Server error:", errorText);
        this.showError(
          `Server error: ${response.status} ${response.statusText}`,
        );
        return;
      }

      const result = await response.json();
      console.log("API response:", result);

      if (result.success) {
        this.data = result;
        this.renderDashboard();
      } else {
        this.showError(
          `API Error: ${result.error || "Failed to generate dashboard"}`,
        );
      }
    } catch (error) {
      console.error("Fetch error:", error);
      this.showError(`Network error: ${error.message}`);
    }
  }

  renderDashboard() {
    // Hide welcome, show dashboard
    document.getElementById("welcomeDiv").style.display = "none";
    document.getElementById("loadingDiv").style.display = "none";
    document.getElementById("errorDiv").style.display = "none";
    document.getElementById("dashboardDiv").style.display = "block";

    // Render each section
    this.renderStats();
    this.renderQualityIssuesSummary();
    this.renderTeamPerformance();
    this.renderTasks();
    this.renderLogs();
    this.renderDaily();
    this.renderQuality();
    this.renderStatistics();
  }

  renderQualityIssuesSummary() {
    const reports = this.data.reports || [];
    const allQualityIssues = {};

    // Aggregate quality issues across all users
    reports.forEach((report) => {
      (report.all_issues || []).forEach((issue) => {
        if (issue.issues_found && issue.issues_found.length > 0) {
          issue.issues_found.forEach((problem) => {
            allQualityIssues[problem] = (allQualityIssues[problem] || 0) + 1;
          });
        }
      });
    });

    // Sort by frequency
    const sorted = Object.entries(allQualityIssues)
      .sort((a, b) => b[1] - a[1])
      .slice(0, 5); // Top 5

    let html =
      '<div class="card mb-4"><div class="card-header"><h6 class="mb-0"><i class="fas fa-exclamation-circle me-2"></i>Top Quality Issues</h6></div><div class="card-body">';

    if (sorted.length === 0) {
      html += '<p class="text-muted">No quality issues found</p>';
    } else {
      html += '<div class="row">';
      sorted.forEach(([issue, count]) => {
        const pct = (
          (count / reports.reduce((sum, r) => sum + (r.total_issues || 0), 0)) *
          100
        ).toFixed(1);
        html += `
          <div class="col-md-4 mb-3">
            <div class="p-3 border rounded">
              <h6 class="mb-2"><i class="fas fa-times-circle text-danger me-2"></i>${issue}</h6>
              <p class="mb-1"><strong>${count}</strong> issues <span class="text-muted">(${pct}%)</span></p>
            </div>
          </div>
        `;
      });
      html += "</div>";
    }

    html += "</div></div>";

    // Insert before team performance
    const statsSection = document.getElementById("overallStats");
    statsSection.insertAdjacentHTML("afterend", html);
  }

  renderStats() {
    const metadata = this.data.metadata || {};
    const reports = this.data.reports || [];

    // Calculate aggregate stats
    const totalIssues = reports.reduce(
      (sum, r) => sum + (r.total_issues || 0),
      0,
    );
    const issuesWithProblems = reports.reduce(
      (sum, r) => sum + (r.issues_with_problems || 0),
      0,
    );
    const avgQuality = reports.length
      ? reports.reduce((sum, r) => sum + (r.overall_quality_score || 0), 0) /
        reports.length
      : 0;
    const totalTime = reports.reduce(
      (sum, r) => sum + (r.total_time_spent || 0),
      0,
    );
    const completionRate = totalIssues
      ? (((totalIssues - issuesWithProblems) / totalIssues) * 100).toFixed(1)
      : 0;

    const html = `
      <div class="col-md-3">
        <div class="card card-stat metric-card">
          <div class="card-body">
            <div class="d-flex justify-content-between">
              <div>
                <h6 class="text-muted mb-1">Total Tasks</h6>
                <h2 class="mb-0">${totalIssues}</h2>
              </div>
              <i class="fas fa-tasks fa-2x text-primary opacity-50"></i>
            </div>
          </div>
        </div>
      </div>

      <div class="col-md-3">
        <div class="card card-stat metric-card">
          <div class="card-body">
            <div class="d-flex justify-content-between">
              <div>
                <h6 class="text-muted mb-1">Quality Score</h6>
                <h2 class="mb-0">${avgQuality.toFixed(1)}%</h2>
              </div>
              <i class="fas fa-star fa-2x ${avgQuality >= 70 ? "text-success" : "text-warning"} opacity-50"></i>
            </div>
            <div class="progress progress-sm mt-2">
              <div class="progress-bar ${avgQuality >= 70 ? "bg-success" : "bg-warning"}" style="width: ${avgQuality}%"></div>
            </div>
          </div>
        </div>
      </div>

      <div class="col-md-3">
        <div class="card card-stat metric-card">
          <div class="card-body">
            <div class="d-flex justify-content-between">
              <div>
                <h6 class="text-muted mb-1">Completion Rate</h6>
                <h2 class="mb-0">${completionRate}%</h2>
              </div>
              <i class="fas fa-check-circle fa-2x text-success opacity-50"></i>
            </div>
            <div class="progress progress-sm mt-2">
              <div class="progress-bar bg-success" style="width: ${completionRate}%"></div>
            </div>
          </div>
        </div>
      </div>

      <div class="col-md-3">
        <div class="card card-stat metric-card">
          <div class="card-body">
            <div class="d-flex justify-content-between">
              <div>
                <h6 class="text-muted mb-1">Total Time</h6>
                <h2 class="mb-0">${this.formatTime(totalTime)}</h2>
              </div>
              <i class="fas fa-hourglass-end fa-2x text-info opacity-50"></i>
            </div>
          </div>
        </div>
      </div>
    `;

    document.getElementById("overallStats").innerHTML = html;
  }

  renderTeamPerformance() {
    const reports = this.data.reports || [];

    let html = '<div class="row">';
    reports.forEach((report) => {
      const completionPct = report.total_issues
        ? (
            ((report.total_issues - report.issues_with_problems) /
              report.total_issues) *
            100
          ).toFixed(1)
        : 0;
      const qualityColor =
        report.overall_quality_score >= 70
          ? "success"
          : report.overall_quality_score >= 40
            ? "warning"
            : "danger";

      html += `
        <div class="col-md-6 mb-3">
          <div class="card">
            <div class="card-body">
              <h6 class="card-title">${report.username}</h6>
              <div class="mb-2">
                <div class="d-flex justify-content-between mb-1">
                  <span class="small">Quality</span>
                  <span class="small"><strong>${report.overall_quality_score.toFixed(1)}%</strong></span>
                </div>
                <div class="progress progress-sm">
                  <div class="progress-bar bg-${qualityColor}" style="width: ${report.overall_quality_score}%"></div>
                </div>
              </div>
              <div class="mb-2">
                <div class="d-flex justify-content-between mb-1">
                  <span class="small">Completion</span>
                  <span class="small"><strong>${completionPct}%</strong></span>
                </div>
                <div class="progress progress-sm">
                  <div class="progress-bar bg-success" style="width: ${completionPct}%"></div>
                </div>
              </div>
              <div class="small text-muted">
                ${report.total_issues} tasks | ${report.total_time_spent_formatted} spent
              </div>
            </div>
          </div>
        </div>
      `;
    });
    html += "</div>";

    document.getElementById("teamPerformance").innerHTML = html;
  }

  renderTasks() {
    const reports = this.data.reports || [];
    let html = "";

    reports.forEach((report) => {
      html += `
        <div class="mb-4">
          <h6 class="mb-3"><i class="fas fa-user me-2"></i>${report.username}</h6>
          <div class="table-responsive">
            <table class="table table-sm">
              <thead>
                <tr>
                  <th>Issue</th>
                  <th>Status</th>
                  <th>Quality</th>
                  <th>Time</th>
                  <th>Problems</th>
                </tr>
              </thead>
              <tbody>
                ${(report.all_issues || [])
                  .map(
                    (issue) => `
                  <tr>
                    <td>
                      <a href="javascript:void(0)" class="text-decoration-none" onclick="window.dashboard.showTaskDetails(${JSON.stringify(issue).replace(/"/g, "&quot;")})">
                        <strong>${issue.issue_key}</strong>
                      </a>
                    </td>
                    <td><span class="badge bg-secondary">${issue.status}</span></td>
                    <td><span class="badge ${issue.quality_score >= 90 ? "bg-success" : issue.quality_score >= 70 ? "bg-warning" : "bg-danger"}">${issue.quality_score.toFixed(0)}%</span></td>
                    <td>${issue.total_time_spent_formatted}</td>
                    <td>${issue.issues_found ? issue.issues_found.length : 0}</td>
                  </tr>
                `,
                  )
                  .join("")}
              </tbody>
            </table>
          </div>
        </div>
      `;
    });

    document.getElementById("tasksContainer").innerHTML =
      html || '<p class="text-muted">No tasks found</p>';
  }

  renderLogs() {
    const allLogs = [];
    const reports = this.data.reports || [];

    reports.forEach((report) => {
      (report.all_issues || []).forEach((issue) => {
        (issue.worklogs || []).forEach((log) => {
          allLogs.push({
            issue_key: issue.issue_key,
            author: log.author,
            time_spent: log.time_spent,
            started: log.started,
            comment: log.comment,
          });
        });
      });
    });

    let html = '<div class="table-responsive">';
    html += '<table class="table table-sm table-hover">';
    html += `
      <thead>
        <tr>
          <th>Issue</th>
          <th>Author</th>
          <th>Date</th>
          <th>Time</th>
          <th>Comment</th>
        </tr>
      </thead>
      <tbody>
        ${allLogs
          .map(
            (log) => `
          <tr onclick="window.dashboard.showLogDetails(${JSON.stringify(log).replace(/"/g, "&quot;")})">
            <td><strong>${log.issue_key}</strong></td>
            <td>${log.author}</td>
            <td>${log.started ? new Date(log.started).toLocaleDateString() : "N/A"}</td>
            <td><span class="badge bg-info">${log.time_spent}</span></td>
            <td><span class="comment-cell" title="${log.comment || "-"}">${log.comment ? log.comment.substring(0, 40) + "..." : "-"}</span></td>
          </tr>
        `,
          )
          .join("")}
      </tbody>
    `;
    html += "</table></div>";

    if (allLogs.length === 0) {
      html = '<p class="text-muted">No logs found</p>';
    }

    document.getElementById("logsContainer").innerHTML = html;
  }

  renderQuality() {
    const reports = this.data.reports || [];
    let html = "";

    reports.forEach((report) => {
      const issues = (report.all_issues || []).filter(
        (i) => i.issues_found && i.issues_found.length > 0,
      );

      html += `
        <div class="mb-4">
          <h6 class="mb-3"><i class="fas fa-user me-2"></i>${report.username}</h6>
      `;

      if (issues.length === 0) {
        html += '<p class="text-muted">No quality issues found</p>';
      } else {
        html +=
          '<div class="table-responsive"><table class="table table-sm"><thead><tr><th>Issue</th><th>Problems</th></tr></thead><tbody>';
        issues.forEach((issue) => {
          html += `
            <tr>
              <td><strong>${issue.issue_key}</strong></td>
              <td>${issue.issues_found.map((p) => `<small class="badge bg-danger">${p}</small>`).join(" ")}</td>
            </tr>
          `;
        });
        html += "</tbody></table></div>";
      }

      html += "</div>";
    });

    document.getElementById("qualityContainer").innerHTML = html;
  }

  renderDaily() {
    const reports = this.data.reports || [];
    const dailyData = {};

    // Group worklogs by date
    reports.forEach((report) => {
      (report.all_issues || []).forEach((issue) => {
        (issue.worklogs || []).forEach((log) => {
          const dateStr = log.started
            ? new Date(log.started).toLocaleDateString()
            : "Unknown";
          if (!dailyData[dateStr]) {
            dailyData[dateStr] = {
              count: 0,
              time: 0,
              tasks: new Set(),
              users: new Set(),
            };
          }
          dailyData[dateStr].count++;
          dailyData[dateStr].time += log.time_spent_seconds || 0;
          dailyData[dateStr].tasks.add(issue.issue_key);
          dailyData[dateStr].users.add(log.author);
        });
      });
    });

    const dates = Object.keys(dailyData).sort().reverse();
    let html =
      '<div class="table-responsive"><table class="table table-sm"><thead><tr><th>Date</th><th>Tasks</th><th>Contributors</th><th>Worklogs</th><th>Time Spent</th></tr></thead><tbody>';

    dates.forEach((date) => {
      const data = dailyData[date];
      html += `
        <tr>
          <td><strong>${date}</strong></td>
          <td><span class="badge bg-primary">${data.tasks.size}</span></td>
          <td><small>${Array.from(data.users).join(", ")}</small></td>
          <td>${data.count}</td>
          <td>${this.formatTime(data.time)}</td>
        </tr>
      `;
    });

    html += "</tbody></table></div>";

    if (dates.length === 0) {
      html = '<p class="text-muted">No data for selected period</p>';
    }

    document.getElementById("dailyContainer").innerHTML = html;
  }

  formatTime(seconds) {
    const hours = Math.floor(seconds / 3600);
    const minutes = Math.floor((seconds % 3600) / 60);
    if (hours > 0) return `${hours}h ${minutes}m`;
    return `${minutes}m`;
  }

  showTaskDetails(issue) {
    const modal = new bootstrap.Modal(
      document.getElementById("taskDetailModal"),
    );
    document.getElementById("taskDetailTitle").textContent =
      `${issue.issue_key} - Details`;

    const reviewersList =
      issue.reviewers && issue.reviewers.length > 0
        ? issue.reviewers
            .map((r) => `<span class="badge bg-info me-1">${r}</span>`)
            .join("")
        : '<span class="text-muted">-</span>';

    const problemsList =
      issue.issues_found && issue.issues_found.length > 0
        ? issue.issues_found
            .map(
              (p) => `<li><span class="badge bg-danger me-2">${p}</span></li>`,
            )
            .join("")
        : '<li class="text-muted">No quality issues</li>';

    const worklogsHtml =
      issue.worklogs && issue.worklogs.length > 0
        ? issue.worklogs
            .map(
              (w, idx) => `
        <div class="card mb-2">
          <div class="card-body p-2">
            <div class="d-flex justify-content-between mb-1">
              <strong>${w.author}</strong>
              <small class="text-muted">${w.started ? new Date(w.started).toLocaleDateString() : "N/A"}</small>
            </div>
            <div class="mb-1"><strong>${w.time_spent}</strong> spent</div>
            <p class="mb-0 text-muted"><small>${w.comment || "No comment"}</small></p>
          </div>
        </div>
      `,
            )
            .join("")
        : '<p class="text-muted">No worklogs</p>';

    const html = `
      <div class="row mb-3">
        <div class="col-md-6">
          <p><strong>Status:</strong> <span class="badge bg-secondary">${issue.status}</span></p>
          <p><strong>Assignee:</strong> ${issue.assignee || "-"}</p>
          <p><strong>Quality Score:</strong> 
            <span class="badge ${issue.quality_score >= 90 ? "bg-success" : issue.quality_score >= 70 ? "bg-warning" : "bg-danger"}">
              ${issue.quality_score.toFixed(0)}%
            </span>
          </p>
        </div>
        <div class="col-md-6">
          <p><strong>Time Spent:</strong> ${issue.total_time_spent_formatted || "-"}</p>
          <p><strong>Problems Found:</strong> ${issue.issues_found ? issue.issues_found.length : 0}</p>
          <p><strong>Reviewers:</strong><br/>${reviewersList}</p>
        </div>
      </div>

      <div class="mb-3">
        <h6>Quality Issues</h6>
        <ul class="list-unstyled">${problemsList}</ul>
      </div>

      <div class="mb-3">
        <h6>Worklogs</h6>
        ${worklogsHtml}
      </div>

      <div class="alert alert-info">
        <small><strong>Description:</strong> ${issue.has_description ? "✓ Present" : "✗ Missing"} | 
        <strong>DoD:</strong> ${issue.has_dod ? "✓ Present" : "✗ Missing"} | 
        <strong>Acceptance Criteria:</strong> ${issue.has_acceptance_criteria ? "✓ Present" : "✗ Missing"}</small>
      </div>
    `;

    document.getElementById("taskDetailContent").innerHTML = html;

    // Set Jira link
    if (this.jiraUrl) {
      const jiraLinkBtn = document.getElementById("openJiraLink");
      jiraLinkBtn.href = `${this.jiraUrl}/browse/${issue.issue_key}`;
      jiraLinkBtn.target = "_blank";
      jiraLinkBtn.rel = "noopener noreferrer";
    }

    modal.show();
  }

  showLogDetails(log) {
    const modal = new bootstrap.Modal(
      document.getElementById("logDetailModal"),
    );

    const startDate = log.started ? new Date(log.started) : null;
    const dateStr = startDate ? startDate.toLocaleDateString("fa-IR") : "N/A";
    const timeStr = startDate ? startDate.toLocaleTimeString("fa-IR") : "N/A";

    const html = `
      <div class="card mb-3">
        <div class="card-body">
          <h6>Issue: <strong>${log.issue_key}</strong></h6>
          <hr/>
          <p><strong>Author:</strong> ${log.author}</p>
          <p><strong>Date:</strong> ${dateStr}</p>
          <p><strong>Time:</strong> ${timeStr}</p>
          <p><strong>Time Spent:</strong> <span class="badge bg-info">${log.time_spent}</span></p>
          <hr/>
          <h6>Comment</h6>
          <p class="text-muted" style="white-space: pre-wrap; word-break: break-word;">
            ${log.comment || "<em>No comment provided</em>"}
          </p>
        </div>
      </div>
    `;

    document.getElementById("logDetailContent").innerHTML = html;
    modal.show();
  }

  showLoading() {
    document.getElementById("welcomeDiv").style.display = "none";
    document.getElementById("dashboardDiv").style.display = "none";
    document.getElementById("errorDiv").style.display = "none";
    document.getElementById("loadingDiv").style.display = "block";
  }

  renderStatistics() {
    const reports = this.data.reports || [];

    // Guard against empty reports
    if (!reports || reports.length === 0) {
      document.getElementById("statsContainer").innerHTML =
        '<p class="text-muted">No data available for statistics</p>';
      return;
    }

    let totalTasks = 0;
    let totalTime = 0;
    let totalQualityIssues = 0;
    let avgQualityScore = 0;
    let tasksByStatus = {};
    let qualityDistribution = { excellent: 0, good: 0, fair: 0, poor: 0 };

    reports.forEach((report) => {
      (report.all_issues || []).forEach((issue) => {
        totalTasks++;
        totalQualityIssues += (issue.issues_found || []).length;
        const score = issue.quality_score || 0;
        avgQualityScore += score;

        const status = issue.status || "Unknown";
        tasksByStatus[status] = (tasksByStatus[status] || 0) + 1;

        if (score >= 90) qualityDistribution.excellent++;
        else if (score >= 70) qualityDistribution.good++;
        else if (score >= 50) qualityDistribution.fair++;
        else qualityDistribution.poor++;
      });
    });

    avgQualityScore =
      totalTasks > 0 ? (avgQualityScore / totalTasks).toFixed(1) : 0;

    let html = `
      <div class="row mb-4">
        <div class="col-md-3">
          <div class="card card-stat">
            <div class="card-body">
              <h6 class="text-muted mb-2">Total Tasks</h6>
              <h3 class="text-primary">${totalTasks}</h3>
            </div>
          </div>
        </div>
        <div class="col-md-3">
          <div class="card card-stat">
            <div class="card-body">
              <h6 class="text-muted mb-2">Avg Quality Score</h6>
              <h3 class="${avgQualityScore >= 80 ? "text-success" : avgQualityScore >= 60 ? "text-warning" : "text-danger"}">${avgQualityScore}%</h3>
            </div>
          </div>
        </div>
        <div class="col-md-3">
          <div class="card card-stat">
            <div class="card-body">
              <h6 class="text-muted mb-2">Quality Issues</h6>
              <h3 class="text-danger">${totalQualityIssues}</h3>
            </div>
          </div>
        </div>
        <div class="col-md-3">
          <div class="card card-stat">
            <div class="card-body">
              <h6 class="text-muted mb-2">Team Members</h6>
              <h3 class="text-info">${reports.length}</h3>
            </div>
          </div>
        </div>
      </div>

      <div class="row">
        <div class="col-md-6">
          <div class="card">
            <div class="card-header">
              <h6 class="mb-0">Tasks by Status</h6>
            </div>
            <div class="card-body">
              ${Object.entries(tasksByStatus)
                .map(
                  ([status, count]) => `
                <div class="mb-3">
                  <div class="d-flex justify-content-between mb-1">
                    <span>${status}</span>
                    <span class="badge bg-secondary">${count}</span>
                  </div>
                  <div class="progress" style="height: 20px;">
                    <div class="progress-bar" style="width: ${(count / totalTasks) * 100}%"></div>
                  </div>
                </div>
              `,
                )
                .join("")}
            </div>
          </div>
        </div>

        <div class="col-md-6">
          <div class="card">
            <div class="card-header">
              <h6 class="mb-0">Quality Score Distribution</h6>
            </div>
            <div class="card-body">
              <div class="mb-3">
                <div class="d-flex justify-content-between mb-1">
                  <span>Excellent (90+%)</span>
                  <span class="badge bg-success">${qualityDistribution.excellent}</span>
                </div>
                <div class="progress" style="height: 20px;">
                  <div class="progress-bar bg-success" style="width: ${(qualityDistribution.excellent / totalTasks) * 100}%"></div>
                </div>
              </div>
              <div class="mb-3">
                <div class="d-flex justify-content-between mb-1">
                  <span>Good (70-89%)</span>
                  <span class="badge bg-info">${qualityDistribution.good}</span>
                </div>
                <div class="progress" style="height: 20px;">
                  <div class="progress-bar bg-info" style="width: ${(qualityDistribution.good / totalTasks) * 100}%"></div>
                </div>
              </div>
              <div class="mb-3">
                <div class="d-flex justify-content-between mb-1">
                  <span>Fair (50-69%)</span>
                  <span class="badge bg-warning">${qualityDistribution.fair}</span>
                </div>
                <div class="progress" style="height: 20px;">
                  <div class="progress-bar bg-warning" style="width: ${(qualityDistribution.fair / totalTasks) * 100}%"></div>
                </div>
              </div>
              <div class="mb-3">
                <div class="d-flex justify-content-between mb-1">
                  <span>Poor (Below 50%)</span>
                  <span class="badge bg-danger">${qualityDistribution.poor}</span>
                </div>
                <div class="progress" style="height: 20px;">
                  <div class="progress-bar bg-danger" style="width: ${(qualityDistribution.poor / totalTasks) * 100}%"></div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div class="row mt-4">
        <div class="col-12">
          <div class="card">
            <div class="card-header">
              <h6 class="mb-0">Team Member Performance</h6>
            </div>
            <div class="card-body">
              <div class="table-responsive">
                <table class="table table-sm table-hover">
                  <thead>
                    <tr>
                      <th>Member</th>
                      <th>Tasks</th>
                      <th>Avg Quality</th>
                      <th>Time Spent</th>
                      <th>Issues Found</th>
                    </tr>
                  </thead>
                  <tbody>
                    ${reports
                      .map(
                        (report) => `
                      <tr>
                        <td><strong>${report.username}</strong></td>
                        <td>${(report.all_issues || []).length}</td>
                        <td>
                          <span class="badge ${
                            (report.overall_quality_score || 0) >= 80
                              ? "bg-success"
                              : (report.overall_quality_score || 0) >= 60
                                ? "bg-warning"
                                : "bg-danger"
                          }">
                            ${(report.overall_quality_score || 0).toFixed(0)}%
                          </span>
                        </td>
                        <td>${report.total_time_spent_formatted || "-"}</td>
                        <td><span class="badge bg-danger">${report.issues_with_problems || 0}</span></td>
                      </tr>
                    `,
                      )
                      .join("")}
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        </div>
      </div>
    `;

    document.getElementById("statsContainer").innerHTML = html;
  }

  exportToCSV() {
    const reports = this.data.reports || [];
    let csvContent = "data:text/csv;charset=utf-8,";

    // Header row
    const headers = [
      "Username",
      "Issue Key",
      "Status",
      "Quality Score",
      "Quality Issues",
      "Time Spent",
      "Assignee",
      "Reviewers",
    ];
    csvContent += headers.join(",") + "\n";

    // Data rows
    reports.forEach((report) => {
      (report.all_issues || []).forEach((issue) => {
        const row = [
          `"${report.username}"`,
          issue.issue_key,
          issue.status,
          issue.quality_score,
          (issue.issues_found || []).length,
          issue.total_time_spent_formatted || "-",
          `"${issue.assignee || "-"}"`,
          `"${(issue.reviewers || []).join("; ")}"`,
        ];
        csvContent += row.join(",") + "\n";
      });
    });

    // Create download link
    const encodedUri = encodeURI(csvContent);
    const link = document.createElement("a");
    link.setAttribute("href", encodedUri);
    link.setAttribute(
      "download",
      `jira-quality-report-${new Date().toISOString().split("T")[0]}.csv`,
    );
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  }

  showError(message) {
    document.getElementById("errorMessage").textContent = message;
    console.log("Showing error:", message);
    document.getElementById("welcomeDiv").style.display = "none";
    document.getElementById("dashboardDiv").style.display = "none";
    document.getElementById("loadingDiv").style.display = "none";
    document.getElementById("errorDiv").style.display = "block";
  }
}

document.addEventListener("DOMContentLoaded", () => {
  window.dashboard = new JiraDashboard();
});
