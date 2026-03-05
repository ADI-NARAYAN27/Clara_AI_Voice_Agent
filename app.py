"""
Clara Answers Automation Dashboard

A professional web interface for managing AI voice agent onboarding automation.
This dashboard allows you to upload transcripts, generate agent configurations,
and track changes across versions.

Author: Clara Answers Team
Version: 1.0.0
"""

from flask import Flask, render_template, request, jsonify, send_file, redirect, url_for
import os
import json
from pathlib import Path
from werkzeug.utils import secure_filename
from datetime import datetime

from pipeline import ClaraPipeline

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Ensure upload directory exists
Path(app.config['UPLOAD_FOLDER']).mkdir(parents=True, exist_ok=True)

# Initialize pipeline
pipeline = ClaraPipeline()


@app.route('/')
def index():
    """Main dashboard"""
    accounts = pipeline.list_all_accounts()
    
    # Calculate statistics
    total_accounts = len(accounts)
    v1_only = sum(1 for acc in accounts if len(acc.get('versions', [])) == 1)
    v2_complete = sum(1 for acc in accounts if len(acc.get('versions', [])) == 2)
    
    return render_template('index.html', 
                         accounts=accounts,
                         total_accounts=total_accounts,
                         v1_only=v1_only,
                         v2_complete=v2_complete)


@app.route('/account/<account_id>')
def account_detail(account_id):
    """Account detail view"""
    account_info = pipeline.get_account_info(account_id)
    
    if not account_info:
        return "Account not found", 404
    
    # Load v1 data if exists
    v1_data = None
    v1_dir = Path(pipeline.output_base_dir) / account_id / "v1"
    if v1_dir.exists():
        v1_memo_path = v1_dir / "account_memo.json"
        v1_spec_path = v1_dir / "agent_spec.json"
        
        if v1_memo_path.exists():
            with open(v1_memo_path, 'r') as f:
                v1_memo = json.load(f)
            
            v1_spec = None
            if v1_spec_path.exists():
                with open(v1_spec_path, 'r') as f:
                    v1_spec = json.load(f)
            
            v1_data = {
                "memo": v1_memo,
                "spec": v1_spec
            }
    
    # Load v2 data if exists
    v2_data = None
    v2_dir = Path(pipeline.output_base_dir) / account_id / "v2"
    if v2_dir.exists():
        v2_memo_path = v2_dir / "account_memo.json"
        v2_spec_path = v2_dir / "agent_spec.json"
        changes_path = v2_dir / "changes.json"
        
        if v2_memo_path.exists():
            with open(v2_memo_path, 'r') as f:
                v2_memo = json.load(f)
            
            v2_spec = None
            if v2_spec_path.exists():
                with open(v2_spec_path, 'r') as f:
                    v2_spec = json.load(f)
            
            changes = None
            if changes_path.exists():
                with open(changes_path, 'r') as f:
                    changes = json.load(f)
            
            v2_data = {
                "memo": v2_memo,
                "spec": v2_spec,
                "changes": changes
            }
    
    return render_template('account_detail.html', 
                         account=account_info,
                         v1=v1_data,
                         v2=v2_data)


@app.route('/upload', methods=['GET', 'POST'])
def upload():
    """Upload and process transcript"""
    if request.method == 'GET':
        return render_template('upload.html')
    
    # Handle POST
    if 'transcript' not in request.files:
        return jsonify({"error": "No file uploaded"}), 400
    
    file = request.files['transcript']
    if file.filename == '':
        return jsonify({"error": "No file selected"}), 400
    
    account_id = request.form.get('account_id', '').strip()
    company_name = request.form.get('company_name', '').strip()
    transcript_type = request.form.get('transcript_type', 'demo')
    
    if not account_id:
        return jsonify({"error": "Account ID is required"}), 400
    
    # Save uploaded file
    filename = secure_filename(file.filename)
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    saved_filename = f"{account_id}_{transcript_type}_{timestamp}_{filename}"
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], saved_filename)
    file.save(filepath)
    
    try:
        # Process based on type
        if transcript_type == 'demo':
            if not company_name:
                return jsonify({"error": "Company name is required for demo transcripts"}), 400
            
            result = pipeline.process_demo_transcript(filepath, account_id, company_name)
        
        elif transcript_type == 'onboarding':
            result = pipeline.process_onboarding_transcript(filepath, account_id)
        
        else:
            return jsonify({"error": "Invalid transcript type"}), 400
        
        if result.get("status") == "error":
            return jsonify(result), 400
        
        return jsonify({
            "status": "success",
            "message": f"Successfully processed {transcript_type} transcript",
            "result": result,
            "redirect": url_for('account_detail', account_id=account_id)
        })
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/accounts')
def api_accounts():
    """API endpoint for accounts list"""
    accounts = pipeline.list_all_accounts()
    return jsonify(accounts)


@app.route('/api/account/<account_id>')
def api_account(account_id):
    """API endpoint for account details"""
    account_info = pipeline.get_account_info(account_id)
    
    if not account_info:
        return jsonify({"error": "Account not found"}), 404
    
    return jsonify(account_info)


@app.route('/download/<account_id>/<version>/<filename>')
def download_file(account_id, version, filename):
    """Download a specific file"""
    filepath = Path(pipeline.output_base_dir) / account_id / version / filename
    
    if not filepath.exists():
        return "File not found", 404
    
    return send_file(filepath, as_attachment=True)


@app.route('/view_diff/<account_id>')
def view_diff(account_id):
    """View HTML diff report"""
    html_path = Path(pipeline.output_base_dir) / account_id / "v2" / "changes_report.html"
    
    if not html_path.exists():
        return "Diff report not found", 404
    
    return send_file(html_path)


@app.template_filter('json_pretty')
def json_pretty_filter(value):
    """Template filter for pretty JSON"""
    return json.dumps(value, indent=2)


if __name__ == '__main__':
    print("=" * 60)
    print("Clara Answers Automation Dashboard")
    print("=" * 60)
    print(f"Starting server...")
    print(f"Access dashboard at: http://127.0.0.1:5000")
    print("=" * 60)
    app.run(debug=True, host='0.0.0.0', port=5000)
