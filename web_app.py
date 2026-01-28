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
import os
os.environ['FLASK_ENV'] = 'production'

# Create templates and static directories
Path("templates").mkdir(exist_ok=True)
Path("static").mkdir(exist_ok=True)
Path("reports").mkdir(exist_ok=True)


@app.route('/')
def index():
    """Main page"""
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
            asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
        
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
            asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
        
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
            asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
        
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            users_dict = loop.run_until_complete(get_users_in_project(project_key))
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
            asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
        
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            # Get parameters from query string (GET) or JSON body (POST)
            if request.method == 'GET':
                project_key = request.args.get('project')
                sprint_id = request.args.get('sprint')
                username = request.args.get('username')
                try:
                    limit = int(request.args.get('limit', 50))  # Default limit
                except (ValueError, TypeError):
                    limit = 50
            else:
                data = request.json or {}
                project_key = data.get('project')
                sprint_id = data.get('sprint')
                username = data.get('user')
                limit = data.get('limit', 50)  # Default limit
            
            # Get issues
            issue_keys = loop.run_until_complete(get_user_issues(project_key, sprint_id, username))
            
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
                results = loop.run_until_complete(asyncio.gather(*tasks, return_exceptions=True))
                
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
            
            # Generate reports
            user_reports = checker.generate_user_reports(quality_checks)
            
            # Convert to JSON-serializable format
            report_data = []
            for report in user_reports:
                report_dict = report.model_dump()
                # Convert datetime objects to strings
                for issue in report_dict.get('all_issues', []):
                    if 'created' in issue:
                        issue['created'] = issue['created'].isoformat() if issue['created'] else None
                    if 'updated' in issue:
                        issue['updated'] = issue['updated'].isoformat() if issue['updated'] else None
                    
                    # Convert worklog and comment datetimes
                    for worklog in issue.get('worklogs', []):
                        if 'started' in worklog:
                            worklog['started'] = worklog['started'].isoformat() if worklog['started'] else None
                    
                    for comment in issue.get('comments', []):
                        if 'created' in comment:
                            comment['created'] = comment['created'].isoformat() if comment['created'] else None
                        if 'updated' in comment:
                            comment['updated'] = comment['updated'].isoformat() if comment['updated'] else None
                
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
                json.dump(enhanced_data, f, indent=2, ensure_ascii=False, default=str)
            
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
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': str(e),
            'traceback': traceback.format_exc()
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
