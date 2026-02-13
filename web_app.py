#!/usr/bin/env python3
"""
Jira Quality Checker Web Interface
Flask web application for easy team usage
"""

from flask import Flask, render_template, request, jsonify, send_file
from flask_cors import CORS
import asyncio
import json
import os
from datetime import datetime
from pathlib import Path

from check_user_tasks import get_projects, get_sprints, get_users_in_project, get_user_issues
from issue_quality_checker import IssueQualityChecker
from report_sender import ReportSender

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Set environment variable to disable console output
os.environ['FLASK_ENV'] = 'production'

# Create templates and static directories
Path("templates").mkdir(exist_ok=True)
Path("static").mkdir(exist_ok=True)
Path("reports").mkdir(exist_ok=True)


@app.route('/')
def index():
    """Main page - Dashboard"""
    return render_template('dashboard.html')


@app.route('/old')
def old_index():
    """Old page for backward compatibility"""
    return render_template('index.html')


@app.route('/test_frontend.html')
def test_frontend():
    """Test frontend page"""
    return send_file('test_frontend.html')


def sync_api_projects():
    """Get list of projects - sync wrapper"""
    try:
        # Fix for Windows event loop issues
        if os.name == 'nt':  # Windows
            asyncio.set_event_loop_policy(
                asyncio.WindowsProactorEventLoopPolicy())

        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            projects = loop.run_until_complete(get_projects())
            return jsonify({
                'success': True,
                'projects': projects
            })
        finally:
            loop.close()
    except Exception as e:
        import traceback
        return jsonify({
            'success': False,
            'error': str(e),
            'traceback': traceback.format_exc()
        }), 500


def sync_api_sprints(project_key):
    """Get sprints for a project - sync wrapper"""
    try:
        # Fix for Windows event loop issues
        if os.name == 'nt':  # Windows
            asyncio.set_event_loop_policy(
                asyncio.WindowsProactorEventLoopPolicy())

        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            sprints = loop.run_until_complete(get_sprints(project_key))
            return jsonify({
                'success': True,
                'sprints': sprints
            })
        finally:
            loop.close()
    except Exception as e:
        import traceback
        return jsonify({
            'success': False,
            'error': str(e),
            'traceback': traceback.format_exc()
        }), 500


def sync_api_users(project_key):
    """Get users in a project - sync wrapper"""
    try:
        # Fix for Windows event loop issues
        if os.name == 'nt':  # Windows
            asyncio.set_event_loop_policy(
                asyncio.WindowsProactorEventLoopPolicy())

        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            users_dict = loop.run_until_complete(
                get_users_in_project(project_key))
            # Convert dict to list of objects
            users = [
                {'name': name, 'email': email}
                for name, email in users_dict.items()
            ]
            return jsonify({
                'success': True,
                'users': users
            })
        finally:
            loop.close()
    except Exception as e:
        import traceback
        return jsonify({
            'success': False,
            'error': str(e),
            'traceback': traceback.format_exc()
        }), 500


def sync_api_check_quality():
    """Check quality for selected criteria - sync wrapper"""
    try:
        # Fix for Windows event loop issues
        if os.name == 'nt':  # Windows
            asyncio.set_event_loop_policy(
                asyncio.WindowsProactorEventLoopPolicy())

        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            # Get parameters from query string (GET) or JSON body (POST)
            if request.method == 'GET':
                project_key = request.args.get('project')
                sprint_id = request.args.get('sprint')
                username = request.args.get('username')
                start_date_str = request.args.get('start_date')
                end_date_str = request.args.get('end_date')
                review_mode = request.args.get('review_mode') == 'true'
                try:
                    limit = int(request.args.get('limit', 50))  # Default limit
                except (ValueError, TypeError):
                    limit = 50
            else:
                data = request.json or {}
                project_key = data.get('project')
                sprint_id = data.get('sprint')
                username = data.get('user')
                start_date_str = data.get('start_date')
                end_date_str = data.get('end_date')
                review_mode = data.get('review_mode') == True
                limit = data.get('limit', 50)  # Default limit

            # Parse optional date range
            start_date = None
            end_date = None
            from datetime import datetime
            try:
                if start_date_str:
                    start_date = datetime.fromisoformat(start_date_str).date()
                if end_date_str:
                    end_date = datetime.fromisoformat(end_date_str).date()
            except Exception:
                # ignore parse errors and treat as no range
                start_date = None
                end_date = None

            # Get issues
            try:
                issue_keys = loop.run_until_complete(
                    get_user_issues(project_key, sprint_id, username))
            except Exception as e:
                print(f"Error getting user issues: {e}")
                import traceback
                traceback.print_exc()
                raise

            if not issue_keys:
                return jsonify({
                    'success': False,
                    'error': 'No issues found for the selected criteria'
                })

            # Apply limit
            if limit and limit > 0:
                issue_keys = issue_keys[:limit]

            # Check quality
            checker = IssueQualityChecker()
            quality_checks = []

            batch_size = 10
            for i in range(0, len(issue_keys), batch_size):
                batch = issue_keys[i:i + batch_size]
                tasks = [checker.check_issue_quality(key) for key in batch]
                results = loop.run_until_complete(
                    asyncio.gather(*tasks, return_exceptions=True))

                for issue_key, result in zip(batch, results):
                    if isinstance(result, Exception):
                        continue
                    elif result:
                        quality_checks.append(result)

            if not quality_checks:
                return jsonify({
                    'success': False,
                    'error': 'No issues could be processed'
                })

            # Filter by review mode if enabled
            if review_mode:
                # When review mode is enabled, filter by current user as reviewer
                # Use the username from the form, or show all if not specified
                filtered_checks = []
                for q in quality_checks:
                    # Check if username is in reviewers list
                    if username and username in (q.reviewers or []):
                        filtered_checks.append(q)

                if filtered_checks:
                    quality_checks = filtered_checks
                # If no username selected or no results, don't filter - show all

            # Generate reports
            user_reports = checker.generate_user_reports(quality_checks)

            # Convert to JSON-serializable format and apply optional date-range filtering for worklogs/backlog
            report_data = []
            done_states = {"done", "closed", "resolved"}
            all_logs_in_range = []  # Collect all logs for the summary

            for report in user_reports:
                report_dict = report.model_dump()

                # Prepare backlog completion list for this user (issues whose updated date falls in the range AND status is done-like)
                backlog_completed = []

                # Convert datetime objects to strings and filter worklogs by provided date range
                for issue in report_dict.get('all_issues', []):
                    # created/updated
                    if 'created' in issue:
                        issue['created'] = issue['created'].isoformat(
                        ) if issue['created'] else None
                    if 'updated' in issue:
                        issue['updated'] = issue['updated'].isoformat(
                        ) if issue['updated'] else None

                    # Filter and serialize worklogs
                    filtered_worklogs = []
                    for worklog in issue.get('worklogs', []):
                        wl_started = worklog.get('started')
                        # wl_started is a datetime object here
                        try:
                            wl_date = wl_started.date() if wl_started else None
                        except Exception:
                            wl_date = None

                        # If a date range is provided, skip worklogs outside range
                        if (start_date and wl_date and wl_date < start_date) or (end_date and wl_date and wl_date > end_date):
                            continue

                        if 'started' in worklog and isinstance(worklog.get('started'), (str,)):
                            # already serialized
                            pass
                        else:
                            worklog['started'] = worklog['started'].isoformat(
                            ) if worklog.get('started') else None

                        filtered_worklogs.append(worklog)

                        # Collect for all_logs summary
                        log_entry = {
                            'issue_key': issue.get('issue_key'),
                            'author': worklog.get('author'),
                            'time_spent': worklog.get('time_spent'),
                            'started': worklog.get('started'),
                            'comment': worklog.get('comment')
                        }
                        all_logs_in_range.append(log_entry)

                    issue['worklogs'] = filtered_worklogs

                    # Serialize comments
                    for comment in issue.get('comments', []):
                        if 'created' in comment:
                            comment['created'] = comment['created'].isoformat(
                            ) if comment['created'] else None
                        if 'updated' in comment:
                            comment['updated'] = comment['updated'].isoformat(
                            ) if comment['updated'] else None

                    # Determine if this issue was completed within the requested date range
                    try:
                        updated_dt = issue.get('updated')
                        updated_date = None
                        if updated_dt:
                            # updated_dt is ISO string now
                            from datetime import datetime as _dt
                            updated_date = _dt.fromisoformat(updated_dt).date()
                    except Exception:
                        updated_date = None

                    status = (issue.get('status') or '').lower()
                    if status in done_states and updated_date:
                        if (not start_date or updated_date >= start_date) and (not end_date or updated_date <= end_date):
                            backlog_completed.append(issue.get('issue_key'))

                # Calculate backlog completion percentage
                total_issues = report_dict.get('total_issues', 0)
                completed_count = len(backlog_completed)
                completion_percentage = (
                    completed_count / total_issues * 100) if total_issues > 0 else 0

                # Attach to this report dict for frontend display
                report_dict['backlog_completed'] = backlog_completed
                report_dict['backlog_completion_percentage'] = completion_percentage
                # Add all logs to each report
                report_dict['all_logs'] = all_logs_in_range

                report_data.append(report_dict)

            # Save reports
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')

            # Save CSV
            sender = ReportSender()
            csv_file = sender.export_to_csv(user_reports)

            # Save detailed JSON
            json_file = f"reports/web_quality_report_{timestamp}.json"
            enhanced_data = {
                "metadata": {
                    "timestamp": timestamp,
                    "project": project_key,
                    "sprint": sprint_id,
                    "user": username,
                    "total_issues": len(quality_checks),
                    "issues_with_problems": len([c for c in quality_checks if c.quality_score < 100])
                },
                "user_reports": report_data
            }

            with open(json_file, 'w', encoding='utf-8') as f:
                json.dump(enhanced_data, f, indent=2,
                          ensure_ascii=False, default=str)

            return jsonify({
                'success': True,
                'reports': report_data,
                'metadata': enhanced_data['metadata'],
                'files': {
                    'csv': os.path.basename(csv_file),
                    'json': os.path.basename(json_file)
                }
            })
        finally:
            loop.close()

    except Exception as e:
        import traceback
        error_msg = str(e)
        tb = traceback.format_exc()
        print(f"ERROR in check_quality_route: {error_msg}")
        print(f"Traceback: {tb}")
        return jsonify({
            'success': False,
            'error': error_msg,
            'details': tb if app.debug else "Check server logs for details"
        }), 500


@app.route('/api/download/<filename>')
def api_download(filename):
    """Download generated report files"""
    try:
        file_path = os.path.join('reports', filename)
        if os.path.exists(file_path):
            return send_file(file_path, as_attachment=True)
        else:
            return jsonify({'error': 'File not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500


def run_async_route(f):
    """Decorator to run async functions in Flask routes"""
    def wrapper(*args, **kwargs):
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            return loop.run_until_complete(f(*args, **kwargs))
        finally:
            loop.close()
    wrapper.__name__ = f.__name__
    return wrapper


# Register routes
@app.route('/api/config')
def config_route():
    """Return configuration including Jira URL"""
    try:
        from config import JIRA_URL
        return jsonify({
            'success': True,
            'jira_url': JIRA_URL or 'http://localhost:8080'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/test-connection')
def test_connection():
    """Test Jira connection"""
    try:
        from config import JIRA_URL, JIRA_USERNAME, JIRA_PASSWORD
        import requests
        import urllib3
        urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

        if not JIRA_URL:
            return jsonify({
                'success': False,
                'error': 'JIRA_URL not configured'
            }), 400

        response = requests.get(
            f"{JIRA_URL}/rest/api/2/project",
            auth=(JIRA_USERNAME, JIRA_PASSWORD),
            timeout=10,
            verify=False
        )

        return jsonify({
            'success': response.status_code == 200,
            'status_code': response.status_code,
            'message': 'Connection successful' if response.status_code == 200 else 'Connection failed'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/projects')
def projects_route():
    return sync_api_projects()


@app.route('/api/sprints/<project_key>')
def sprints_route(project_key):
    return sync_api_sprints(project_key)


@app.route('/api/users/<project_key>')
def users_route(project_key):
    return sync_api_users(project_key)


@app.route('/api/check-quality', methods=['GET', 'POST'])
def check_quality_route():
    return sync_api_check_quality()


if __name__ == '__main__':
    print("Starting Jira Quality Checker Web Interface...")
    print("Access the application at: http://localhost:5000")
    print("Make sure your .env file is configured with JIRA credentials")
    app.run(debug=True, host='0.0.0.0', port=5000)
