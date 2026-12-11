import base64
import json
import os
import socket
from flask import Flask, jsonify, render_template_string, request

app = Flask(__name__)
SERVER_HOST = os.getenv("CIPHERCLOUD_HOST", "127.0.0.1")
SERVER_PORT = int(os.getenv("CIPHERCLOUD_PORT", "5050"))

PAGE = r"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>CipherCloud</title>
    <!-- FontAwesome Icons & Chart.js -->
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        :root {
            --bg-page: #ffffff;
            --bg-surface: #ffffff;
            --bg-subtle: #f8fafc;
            --border: #e2e8f0;
            --border-hover: #cbd5e1;
            --text-primary: #0f172a;
            --text-secondary: #475569;
            --text-muted: #94a3b8;
            --accent: #2563eb;
            --accent-hover: #1d4ed8;
            --accent-light: #eff6ff;
            --danger: #ef4444;
            --danger-light: #fef2f2;
            --success: #10b981;
            --success-light: #ecfdf5;
            --purple: #6b5ebd;
            --purple-light: #f2f0ff;
            --warning: #f5803e;
            --radius: 8px;
            --shadow-sm: 0 1px 2px 0 rgb(0 0 0 / 0.05);
            --shadow-md: 0 4px 6px -1px rgb(0 0 0 / 0.07);
        }

        * { box-sizing: border-box; margin: 0; padding: 0; }
        body {
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
            background-color: var(--bg-page);
            color: var(--text-primary);
            font-size: 14px;
            line-height: 1.5;
        }

        /* -------------------------------------------------------------
           AUTHENTICATION SCREEN (WHITE BG, GATED UNTIL LOGIN)
        ------------------------------------------------------------- */
        .auth-canvas {
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            background: #ffffff;
            padding: 20px;
        }
        .auth-card {
            width: 100%;
            max-width: 380px;
            background: #ffffff;
            border: 1px solid var(--border);
            border-radius: 12px;
            padding: 32px 28px;
            box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.05);
        }
        .auth-brand {
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 10px;
            font-size: 20px;
            font-weight: 700;
            color: var(--accent);
            margin-bottom: 24px;
        }
        .auth-tabs {
            display: flex;
            background: var(--bg-subtle);
            padding: 4px;
            border-radius: 8px;
            margin-bottom: 20px;
        }
        .auth-tab {
            flex: 1;
            padding: 8px;
            text-align: center;
            font-weight: 600;
            font-size: 13px;
            color: var(--text-secondary);
            border-radius: 6px;
            cursor: pointer;
            transition: all 0.15s;
        }
        .auth-tab.active {
            background: #ffffff;
            color: var(--text-primary);
            box-shadow: var(--shadow-sm);
        }
        .form-group {
            margin-bottom: 16px;
        }
        .form-group label {
            display: block;
            font-size: 12px;
            font-weight: 600;
            color: var(--text-secondary);
            margin-bottom: 6px;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }
        .form-control {
            width: 100%;
            padding: 10px 14px;
            border: 1px solid var(--border);
            border-radius: 6px;
            font-size: 14px;
            outline: none;
            transition: border 0.15s;
        }
        .form-control:focus {
            border-color: var(--accent);
        }
        .btn {
            display: inline-flex;
            align-items: center;
            justify-content: center;
            gap: 8px;
            padding: 10px 16px;
            border-radius: 6px;
            font-weight: 600;
            font-size: 13px;
            border: none;
            cursor: pointer;
            transition: all 0.15s;
        }
        .btn-primary { background: var(--accent); color: #fff; width: 100%; }
        .btn-primary:hover { background: var(--accent-hover); }
        .btn-secondary { background: var(--bg-subtle); color: var(--text-secondary); border: 1px solid var(--border); }
        .btn-secondary:hover { background: #e2e8f0; color: var(--text-primary); }
        .btn-danger { background: var(--danger); color: #fff; }
        .btn-danger:hover { background: #dc2626; }
        .btn-sm { padding: 6px 12px; font-size: 12px; }

        /* -------------------------------------------------------------
           MAIN APP LAYOUT (HEADER + SIDEBAR + CANVAS)
        ------------------------------------------------------------- */
        .app-wrapper {
            display: none; /* Hidden until authenticated */
            min-height: 100vh;
            flex-direction: column;
        }
        .header {
            height: 56px;
            background: #ffffff;
            border-bottom: 1px solid var(--border);
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding: 0 24px;
            position: sticky;
            top: 0;
            z-index: 10;
        }
        .header-brand {
            font-weight: 700;
            font-size: 16px;
            color: var(--accent);
            display: flex;
            align-items: center;
            gap: 8px;
        }
        .user-pill {
            display: flex;
            align-items: center;
            gap: 12px;
        }
        .user-name {
            font-size: 13px;
            font-weight: 600;
            color: var(--text-secondary);
        }

        .main-layout {
            display: flex;
            flex: 1;
        }
        .sidebar {
            width: 230px;
            background: #ffffff;
            border-right: 1px solid var(--border);
            padding: 20px 0;
            flex-shrink: 0;
        }
        .nav-label {
            padding: 0 20px 8px 20px;
            font-size: 11px;
            font-weight: 700;
            color: var(--text-muted);
            text-transform: uppercase;
        }
        .nav-item {
            display: flex;
            align-items: center;
            gap: 10px;
            padding: 10px 20px;
            color: var(--text-secondary);
            font-weight: 500;
            cursor: pointer;
            transition: all 0.15s;
            border-left: 3px solid transparent;
        }
        .nav-item:hover {
            color: var(--accent);
            background: var(--bg-subtle);
        }
        .nav-item.active {
            color: var(--accent);
            background: var(--accent-light);
            border-left-color: var(--accent);
            font-weight: 600;
        }

        .content-area {
            flex: 1;
            padding: 28px;
            max-width: 1300px;
            background: #ffffff;
        }

        /* Stat Grid */
        .stats-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
            gap: 16px;
            margin-bottom: 24px;
        }
        .stat-card {
            background: #ffffff;
            border: 1px solid var(--border);
            border-radius: 8px;
            padding: 16px;
        }
        .stat-title {
            font-size: 11px;
            font-weight: 700;
            color: var(--text-muted);
            text-transform: uppercase;
            margin-bottom: 4px;
        }
        .stat-value {
            font-size: 22px;
            font-weight: 700;
            color: var(--text-primary);
        }

        /* Card Panels */
        .card {
            background: #ffffff;
            border: 1px solid var(--border);
            border-radius: 8px;
            padding: 20px;
            margin-bottom: 24px;
        }
        .card-header {
            display: flex;
            align-items: center;
            justify-content: space-between;
            margin-bottom: 16px;
        }
        .card-title {
            font-size: 15px;
            font-weight: 700;
            color: var(--text-primary);
        }

        /* Clean Minimal Table */
        .data-table {
            width: 100%;
            border-collapse: collapse;
            font-size: 13px;
        }
        .data-table th {
            text-align: left;
            padding: 10px 14px;
            background: var(--bg-subtle);
            color: var(--text-secondary);
            font-size: 11px;
            font-weight: 700;
            text-transform: uppercase;
            border-bottom: 1px solid var(--border);
        }
        .data-table td {
            padding: 12px 14px;
            border-bottom: 1px solid var(--border);
            color: var(--text-primary);
        }
        .data-table tr:hover { background: var(--bg-subtle); }

        /* Badges */
        .badge {
            display: inline-block;
            padding: 2px 8px;
            border-radius: 4px;
            font-size: 11px;
            font-weight: 600;
        }
        .badge-blue { background: var(--accent-light); color: var(--accent); }
        .badge-green { background: var(--success-light); color: var(--success); }
        .badge-purple { background: var(--purple-light); color: var(--purple); }

        /* Modal Preview Dialog */
        .modal-overlay {
            position: fixed;
            top: 0; left: 0; right: 0; bottom: 0;
            background: rgba(15, 23, 42, 0.5);
            display: flex;
            align-items: center;
            justify-content: center;
            z-index: 1000;
        }
        .modal-box {
            background: #ffffff;
            border-radius: 10px;
            width: 90%;
            max-width: 600px;
            max-height: 85vh;
            display: flex;
            flex-direction: column;
            box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.1);
            overflow: hidden;
        }
        .modal-header {
            padding: 16px 20px;
            border-bottom: 1px solid var(--border);
            display: flex;
            align-items: center;
            justify-content: space-between;
        }
        .modal-body {
            padding: 20px;
            overflow-y: auto;
            flex: 1;
            font-family: monospace;
            font-size: 13px;
            background: var(--bg-subtle);
        }

        /* Responsive layout and keyboard focus */
        button:focus-visible, input:focus-visible, .nav-item:focus-visible, .auth-tab:focus-visible {
            outline: 2px solid var(--accent);
            outline-offset: 2px;
        }
        @media (max-width: 760px) {
            .header { padding: 0 14px; }
            .main-layout { flex-direction: column; }
            .sidebar { width: 100%; display: flex; gap: 4px; padding: 8px; border-right: 0; border-bottom: 1px solid var(--border); overflow-x: auto; }
            .nav-label, #admin-nav-section .nav-label { display: none; }
            #admin-nav-section { display: flex !important; gap: 4px; margin: 0 !important; }
            .nav-item { padding: 9px 12px; white-space: nowrap; border-left: 0; border-radius: 6px; }
            .content-area { padding: 16px; }
            .card { padding: 14px; }
            .card-header { gap: 10px; flex-wrap: wrap; }
            .data-table { min-width: 650px; }
            #view-files .card-header > div { width: 100%; }
            #file-search { width: 100% !important; flex: 1; }
            #view-files .card:first-child > div:nth-of-type(1) { flex-wrap: wrap; }
        }
    </style>
</head>
<body>

    <!-- 1. GATED AUTHENTICATION CANVAS (WHITE BG) -->
    <div id="auth-canvas" class="auth-canvas">
        <div class="auth-card">
            <div class="auth-brand">
                <i class="fa-solid fa-cloud"></i>
                <span>CipherCloud</span>
            </div>

            <!-- Tab Selector -->
            <div class="auth-tabs">
                <div class="auth-tab active" id="tab-login" onclick="setAuthTab('login')">Login</div>
                <div class="auth-tab" id="tab-register" onclick="setAuthTab('register')">Register</div>
            </div>

            <div class="form-group">
                <label>Username</label>
                <input type="text" id="auth-user" class="form-control" placeholder="Enter username" autocomplete="username">
            </div>

            <div class="form-group">
                <label>Password</label>
                <input type="password" id="auth-pass" class="form-control" placeholder="Enter password" autocomplete="current-password">
            </div>

            <button class="btn btn-primary" id="auth-submit-btn" onclick="submitAuth()">Sign In</button>

            <div id="auth-msg" style="margin-top: 14px; font-size: 12px; color: var(--danger); text-align: center; display: none;"></div>
        </div>
    </div>

    <!-- 2. MAIN APP WRAPPER (SHOWN AFTER SUCCESSFUL LOGIN) -->
    <div id="app-wrapper" class="app-wrapper">
        
        <!-- Header Bar -->
        <div class="header">
            <div class="header-brand">
                <i class="fa-solid fa-cloud"></i> ciphercloud
            </div>
            <div class="user-pill">
                <span class="user-name" id="display-username">👤 user1</span>
                <button class="btn btn-danger btn-sm" id="btn-delete-self" onclick="deleteMyAccount()" style="display: none;"><i class="fa-solid fa-user-xmark"></i> Delete Account</button>
                <button class="btn btn-secondary btn-sm" onclick="doLogout()"><i class="fa-solid fa-right-from-bracket"></i> Logout</button>
            </div>
        </div>

        <div class="main-layout">
            
            <!-- Left Sidebar Navigation -->
            <div class="sidebar">
                <div class="nav-label">Navigation</div>
                <div class="nav-item active" id="nav-files" onclick="switchNav('files')">
                    <i class="fa-solid fa-folder-open"></i> My Files
                </div>
                <div class="nav-item" id="nav-profile" onclick="switchNav('profile')">
                    <i class="fa-solid fa-user-gear"></i> My Profile
                </div>

                <!-- Admin Navigation Section (Visible ONLY for admin) -->
                <div id="admin-nav-section" style="display: none; margin-top: 20px;">
                    <div class="nav-label">Admin Control Panel</div>
                    <div class="nav-item" id="nav-admin-dash" onclick="switchNav('admin-dash')">
                        <i class="fa-solid fa-chart-pie"></i> Storage Overview
                    </div>
                    <div class="nav-item" id="nav-admin-db" onclick="switchNav('admin-db')">
                        <i class="fa-solid fa-database"></i> Metadata DB Monitor
                    </div>
                    <!-- DSA metrics are not shown in the main navigation. -->
                    <div class="nav-item" id="nav-admin-logs" onclick="switchNav('admin-logs')">
                        <i class="fa-solid fa-clock-rotate-left"></i> Activity Audit Logs
                    </div>
                </div>
            </div>

            <!-- Content Area -->
            <div class="content-area">
                
                <!-- VIEW 1: MY FILES (USER WORKSPACE) -->
                <div id="view-files">
                    <div class="card">
                        <div class="card-header">
                            <span class="card-title"><i class="fa-solid fa-cloud-arrow-up"></i> Upload File</span>
                        </div>
                        <div style="display: flex; gap: 12px; align-items: center;">
                            <input type="file" id="upload-file-input" class="form-control" style="margin: 0;">
                            <button class="btn btn-primary" style="width: auto; white-space: nowrap;" onclick="uploadFile()"><i class="fa-solid fa-upload"></i> Upload</button>
                        </div>
                        <div id="upload-status" style="margin-top: 10px; font-size: 13px; font-weight: 500;"></div>
                    </div>

                    <div class="card">
                        <div class="card-header">
                            <span class="card-title"><i class="fa-solid fa-list"></i> Stored Files <span id="file-count" class="badge badge-blue">0</span></span>
                            <div style="display:flex; gap:8px; align-items:center; flex-wrap:wrap;">
                                <input type="search" id="file-search" class="form-control" placeholder="Search files..." aria-label="Search stored files" style="width:220px; margin:0;">
                                <button class="btn btn-secondary btn-sm" onclick="loadUserFiles()"><i class="fa-solid fa-rotate"></i> Refresh</button>
                            </div>
                        </div>
                        <table class="data-table">
                            <thead>
                                <tr>
                                    <th>File ID</th>
                                    <th>Filename</th>
                                    <th>Type</th>
                                    <th>Size</th>
                                    <th>Actions</th>
                                </tr>
                            </thead>
                            <tbody id="user-file-tbody">
                                <tr><td colspan="5" style="text-align: center; color: var(--text-muted);">Loading files...</td></tr>
                            </tbody>
                        </table>
                    </div>
                </div>

                <!-- VIEW 2: MY PROFILE & PERSONAL INFO -->
                <div id="view-profile" style="display: none;">
                    <div class="card">
                        <div class="card-header">
                            <span class="card-title"><i class="fa-solid fa-id-card"></i> Personal Account Details</span>
                        </div>
                        <div style="display: grid; grid-template-columns: 140px 1fr; gap: 12px; font-size: 13px;">
                            <strong style="color: var(--text-secondary);">Username:</strong>
                            <span id="prof-username">-</span>

                            <strong style="color: var(--text-secondary);">User ID:</strong>
                            <span id="prof-userid">-</span>

                            <strong style="color: var(--text-secondary);">Account Status:</strong>
                            <span class="badge badge-green">Active User</span>

                            <strong style="color: var(--text-secondary);">Storage Path:</strong>
                            <span id="prof-path" style="font-family: monospace; color: var(--text-muted);">-</span>
                        </div>
                    </div>
                </div>

                <!-- VIEW 3: ADMIN DASHBOARD & USER STORAGE DONUT CHART (ADMIN ONLY) -->
                <div id="view-admin-dash" style="display: none;">
                    <div class="stats-grid">
                        <div class="stat-card">
                            <div class="stat-title">Simultaneous Users</div>
                            <div class="stat-value" id="admin-stat-users">3 Users + Admin</div>
                        </div>
                        <div class="stat-card">
                            <div class="stat-title">Files Stored</div>
                            <div class="stat-value" id="admin-stat-files">0 Files</div>
                        </div>
                        <div class="stat-card">
                            <div class="stat-title">Total System Storage</div>
                            <div class="stat-value" id="admin-stat-size">0 KB</div>
                        </div>
                        <div class="stat-card">
                            <div class="stat-title">C DSA Engine</div>
                            <div class="stat-value">6 Modules</div>
                        </div>
                    </div>

                    <!-- USER STORAGE DISTRIBUTION DONUT CHART -->
                    <div class="card">
                        <div class="card-header">
                            <span class="card-title"><i class="fa-solid fa-chart-pie" style="color: var(--accent);"></i> User Storage Distribution (By Username)</span>
                            <button class="btn btn-secondary btn-sm" onclick="loadAdminDashboard()"><i class="fa-solid fa-rotate"></i> Refresh Chart</button>
                        </div>
                        <p style="font-size: 12px; color: var(--text-secondary); margin-bottom: 16px;">Visualizes exact storage space (in KB) consumed by each individual user account in the system.</p>
                        <div style="height: 280px; position: relative; display: flex; justify-content: center;">
                            <canvas id="storageDonutChart"></canvas>
                        </div>
                    </div>
                </div>

                <!-- VIEW 4: ADMIN METADATA DB MONITOR (ADMIN ONLY) -->
                <div id="view-admin-db" style="display: none;">
                    <div style="background: var(--purple-light); border: 1px solid rgba(107, 93, 189, 0.2); padding: 12px 16px; border-radius: 6px; margin-bottom: 20px; font-size: 12px; color: var(--purple);">
                        <i class="fa-solid fa-shield-cat"></i> <strong>STRICT PRIVACY POLICY:</strong> Admin monitors database metadata, user file names, storage paths, and timestamps. Downloading or viewing private user file content is strictly disabled.
                    </div>

                    <div class="card">
                        <div class="card-header">
                            <span class="card-title"><i class="fa-solid fa-users"></i> Registered Users & Access Control</span>
                            <button class="btn btn-secondary btn-sm" onclick="loadAdminUsers()"><i class="fa-solid fa-rotate"></i> Refresh</button>
                        </div>
                        <table class="data-table">
                            <thead>
                                <tr>
                                    <th>User ID</th>
                                    <th>Username</th>
                                    <th>Status</th>
                                    <th>Action</th>
                                </tr>
                            </thead>
                            <tbody id="admin-users-tbody">
                                <tr><td colspan="4" style="text-align: center; color: var(--text-muted);">Loading users...</td></tr>
                            </tbody>
                        </table>
                    </div>

                    <div class="card">
                        <div class="card-header">
                            <span class="card-title"><i class="fa-solid fa-database"></i> Global File Database Metadata Registry</span>
                            <button class="btn btn-secondary btn-sm" onclick="loadAdminFiles()"><i class="fa-solid fa-rotate"></i> Refresh</button>
                        </div>
                        <table class="data-table">
                            <thead>
                                <tr>
                                    <th>File ID</th>
                                    <th>Owner UID</th>
                                    <th>Original Name</th>
                                    <th>Stored Name</th>
                                    <th>Size</th>
                                    <th>Timestamp</th>
                                    <th>Content Access</th>
                                </tr>
                            </thead>
                            <tbody id="admin-files-tbody">
                                <tr><td colspan="7" style="text-align: center; color: var(--text-muted);">Loading metadata...</td></tr>
                            </tbody>
                        </table>
                    </div>
                </div>

                <!-- VIEW 5: ADMIN LIVE C DATA STRUCTURES (ADMIN ONLY) -->
                <div id="view-admin-dsa" style="display: none;">
                    <div class="card-header">
                        <span class="card-title"><i class="fa-solid fa-microchip"></i> Real-Time C Data Structures & Algorithms Visualizer</span>
                        <button class="btn btn-secondary btn-sm" onclick="loadAdminDSAMetrics()"><i class="fa-solid fa-rotate"></i> Refresh Metrics</button>
                    </div>
                    <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 16px; margin-top: 16px;">
                        <div class="card">
                            <strong>1. Dynamic Array</strong>
                            <p style="font-size: 12px; color: var(--text-secondary); margin-bottom: 10px;">File records batch processing & search buffer</p>
                            <pre id="dsa-array" style="background: var(--bg-subtle); padding: 10px; border-radius: 6px; font-size: 11px; overflow-x: auto; max-height: 200px;">Loading...</pre>
                        </div>
                        <div class="card">
                            <strong>2. Singly Linked List</strong>
                            <p style="font-size: 12px; color: var(--text-secondary); margin-bottom: 10px;">Dynamic in-memory list of active file records</p>
                            <pre id="dsa-list" style="background: var(--bg-subtle); padding: 10px; border-radius: 6px; font-size: 11px; overflow-x: auto; max-height: 200px;">Loading...</pre>
                        </div>
                        <div class="card">
                            <strong>3. LIFO Undo Stack</strong>
                            <p style="font-size: 12px; color: var(--text-secondary); margin-bottom: 10px;">User Session Operations & Undo History</p>
                            <pre id="dsa-stack" style="background: var(--bg-subtle); padding: 10px; border-radius: 6px; font-size: 11px; overflow-x: auto; max-height: 200px;">Loading...</pre>
                        </div>
                        <div class="card">
                            <strong>4. FIFO Request Queue</strong>
                            <p style="font-size: 12px; color: var(--text-secondary); margin-bottom: 10px;">Client incoming request queue management</p>
                            <pre id="dsa-queue" style="background: var(--bg-subtle); padding: 10px; border-radius: 6px; font-size: 11px; overflow-x: auto; max-height: 200px;">Loading...</pre>
                        </div>
                        <div class="card">
                            <strong>5. Separate-Chaining Hash Table</strong>
                            <p style="font-size: 12px; color: var(--text-secondary); margin-bottom: 10px;">O(1) Instant Filename & File ID Index</p>
                            <pre id="dsa-hash" style="background: var(--bg-subtle); padding: 10px; border-radius: 6px; font-size: 11px; overflow-x: auto; max-height: 200px;">Loading...</pre>
                        </div>
                        <div class="card">
                            <strong>6. Folder & File Hierarchy Tree</strong>
                            <p style="font-size: 12px; color: var(--text-secondary); margin-bottom: 10px;">Root -> User Folders -> Files Directory Tree</p>
                            <pre id="dsa-tree" style="background: var(--bg-subtle); padding: 10px; border-radius: 6px; font-size: 11px; overflow-x: auto; max-height: 200px;">Loading...</pre>
                        </div>
                    </div>
                </div>

                <!-- VIEW 6: ADMIN AUDIT LOGS (ADMIN ONLY) -->
                <div id="view-admin-logs" style="display: none;">
                    <div class="card">
                        <div class="card-header">
                            <span class="card-title"><i class="fa-solid fa-list-check"></i> System Audit Activity Logs</span>
                            <button class="btn btn-secondary btn-sm" onclick="loadAdminAuditLogs()"><i class="fa-solid fa-rotate"></i> Refresh Logs</button>
                        </div>
                        <table class="data-table">
                            <thead>
                                <tr>
                                    <th>Log ID</th>
                                    <th>User ID</th>
                                    <th>Action</th>
                                    <th>Target File ID</th>
                                    <th>Status</th>
                                    <th>Timestamp</th>
                                </tr>
                            </thead>
                            <tbody id="admin-logs-tbody">
                                <tr><td colspan="6" style="text-align: center; color: var(--text-muted);">Loading audit logs...</td></tr>
                            </tbody>
                        </table>
                    </div>
                </div>

            </div>
        </div>
    </div>

    <!-- MODAL FILE PREVIEW DIALOG -->
    <div id="modal-preview" class="modal-overlay" style="display: none;" onclick="if(event.target === this) closeModal();">
        <div class="modal-box">
            <div class="modal-header">
                <span style="font-weight: 700;" id="modal-filename">File Preview</span>
                <button class="btn btn-secondary btn-sm" onclick="closeModal()"><i class="fa-solid fa-xmark"></i> Close</button>
            </div>
            <div class="modal-body" id="modal-content">
                Loading content...
            </div>
        </div>
    </div>

    <!-- APP JAVASCRIPT LOGIC -->
    <script>
        let currentUser = null;
        let currentUserId = null;
        let currentUserToken = null;
        let isAdmin = false;
        let authTab = 'login';
        let donutChartInstance = null;
        let cachedUserFiles = [];

        document.getElementById('auth-user').addEventListener('keydown', event => {
            if (event.key === 'Enter') submitAuth();
        });
        document.getElementById('auth-pass').addEventListener('keydown', event => {
            if (event.key === 'Enter') submitAuth();
        });
        document.getElementById('file-search').addEventListener('input', filterUserFiles);

        function setAuthTab(tab) {
            authTab = tab;
            document.getElementById('tab-login').className = tab === 'login' ? 'auth-tab active' : 'auth-tab';
            document.getElementById('tab-register').className = tab === 'register' ? 'auth-tab active' : 'auth-tab';
            document.getElementById('auth-submit-btn').innerText = tab === 'login' ? 'Sign In' : 'Create Account';
            document.getElementById('auth-msg').style.display = 'none';
        }

        async function apiCall(payload) {
            try {
                if(currentUserToken && !payload.session_token) {
                    payload.session_token = currentUserToken;
                }
                const res = await fetch('/api', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify(payload)
                });
                return await res.json();
            } catch(e) {
                return {status: 'error', message: e.toString()};
            }
        }

        async function submitAuth() {
            const u = document.getElementById('auth-user').value.trim();
            const p = document.getElementById('auth-pass').value.trim();
            const msgEl = document.getElementById('auth-msg');
            msgEl.style.display = 'none';

            if(!u || !p) {
                msgEl.innerText = 'Please enter both username and password.';
                msgEl.style.display = 'block';
                return;
            }

            const action = authTab === 'login' ? 'LOGIN' : 'REGISTER';
            const res = await apiCall({action: action, username: u, password: p});

            if (res.status === 'success') {
                if(authTab === 'register') {
                    setAuthTab('login');
                    msgEl.style.color = 'var(--success)';
                    msgEl.innerText = 'Registration successful! Please sign in.';
                    msgEl.style.display = 'block';
                    return;
                }
                currentUser = u;
                currentUserId = res.user_id;
                currentUserToken = res.session_token;
                isAdmin = !!res.is_admin;

                // Hide auth canvas, show app wrapper
                document.getElementById('auth-canvas').style.display = 'none';
                document.getElementById('app-wrapper').style.display = 'flex';
                document.getElementById('display-username').innerText = (isAdmin ? ' Admin: ' : '👤 ') + u;

                // Delete account button is only visible for regular users (not admin)
                document.getElementById('btn-delete-self').style.display = isAdmin ? 'none' : 'inline-block';

                if(isAdmin) {
                    document.getElementById('admin-nav-section').style.display = 'block';
                    switchNav('admin-dash');
                } else {
                    document.getElementById('admin-nav-section').style.display = 'none';
                    switchNav('files');
                }
            } else {
                msgEl.style.color = 'var(--danger)';
                msgEl.innerText = res.message || 'Authentication failed.';
                msgEl.style.display = 'block';
            }
        }

        function switchNav(nav) {
            ['files', 'profile', 'admin-dash', 'admin-db', 'admin-dsa', 'admin-logs'].forEach(n => {
                const el = document.getElementById(`view-${n}`);
                const item = document.getElementById(`nav-${n}`);
                if(el) el.style.display = (n === nav) ? 'block' : 'none';
                if(item) item.className = (n === nav) ? 'nav-item active' : 'nav-item';
            });

            if(nav === 'files') loadUserFiles();
            if(nav === 'profile') loadProfile();
            if(nav === 'admin-dash') loadAdminDashboard();
            if(nav === 'admin-db') { loadAdminUsers(); loadAdminFiles(); }
            if(nav === 'admin-dsa') loadAdminDSAMetrics();
            if(nav === 'admin-logs') loadAdminAuditLogs();
        }

        async function doLogout() {
            await apiCall({action: 'LOGOUT'});
            currentUser = null;
            currentUserToken = null;
            isAdmin = false;

            document.getElementById('btn-delete-self').style.display = 'none';
            document.getElementById('app-wrapper').style.display = 'none';
            document.getElementById('auth-canvas').style.display = 'flex';
        }

        async function deleteMyAccount() {
            if(!confirm("Are you sure you want to permanently delete your account? All your uploaded files and storage directory will be deleted immediately.")) {
                return;
            }
            const res = await apiCall({action: 'DELETE_ACCOUNT', session_token: currentUserToken});
            if(res.status === 'success') {
                alert("Your account and all storage files have been deleted successfully.");
                currentUser = null;
                currentUserToken = null;
                isAdmin = false;
                document.getElementById('btn-delete-self').style.display = 'none';
                document.getElementById('app-wrapper').style.display = 'none';
                document.getElementById('auth-canvas').style.display = 'flex';
                document.getElementById('auth-user').value = '';
                document.getElementById('auth-pass').value = '';
                const msgEl = document.getElementById('auth-msg');
                msgEl.style.color = 'var(--success)';
                msgEl.innerText = 'Account successfully deleted.';
                msgEl.style.display = 'block';
            } else {
                alert(res.message || "Failed to delete account.");
            }
        }

        /* -------------------------------------------------------------
           USER FILE OPERATIONS (UPLOAD, LIST, PREVIEW, DOWNLOAD, DELETE)
        ------------------------------------------------------------- */
        async function uploadFile() {
            const picker = document.getElementById('upload-file-input');
            const statusEl = document.getElementById('upload-status');
            if(!picker.files || picker.files.length === 0) {
                statusEl.style.color = 'var(--danger)';
                statusEl.innerText = 'Please choose a file to upload.';
                return;
            }
            const file = picker.files[0];
            statusEl.style.color = 'var(--accent)';
            statusEl.innerText = `Uploading ${file.name}...`;

            const reader = new FileReader();
            reader.onload = async function(e) {
                const base64Data = e.target.result.split(',')[1];
                const ext = file.name.includes('.') ? file.name.split('.').pop() : 'bin';
                const res = await apiCall({
                    action: 'UPLOAD_START',
                    session_token: currentUserToken,
                    filename: file.name,
                    file_type: ext,
                    file_data: base64Data
                });
                if(res.status === 'success') {
                    statusEl.style.color = 'var(--success)';
                    statusEl.innerText = `Uploaded ${file.name} successfully.`;
                    picker.value = '';
                    loadUserFiles();
                } else {
                    statusEl.style.color = 'var(--danger)';
                    statusEl.innerText = res.message || 'Upload failed.';
                }
            };
            reader.readAsDataURL(file);
        }

        async function loadUserFiles() {
            const tbody = document.getElementById('user-file-tbody');
            tbody.innerHTML = '<tr><td colspan="5" style="text-align:center;color:var(--text-muted);">Loading files...</td></tr>';

            const res = await apiCall({action: 'LIST_FILES', session_token: currentUserToken});
            if (res.status === 'error') {
                cachedUserFiles = [];
                document.getElementById('file-count').innerText = '0';
                tbody.innerHTML = `<tr><td colspan="5" style="text-align:center;color:var(--danger);">${escapeHtml(res.message || 'Could not load files.')}</td></tr>`;
                return;
            }

            cachedUserFiles = Array.isArray(res.files) ? res.files : [];
            document.getElementById('file-count').innerText = String(cachedUserFiles.length);
            filterUserFiles();
        }

        function filterUserFiles() {
            const tbody = document.getElementById('user-file-tbody');
            const query = document.getElementById('file-search').value.trim().toLowerCase();
            const files = cachedUserFiles.filter(file =>
                String(file.original_name || '').toLowerCase().includes(query) ||
                String(file.file_type || '').toLowerCase().includes(query) ||
                String(file.file_id || '').includes(query)
            );

            if (!files.length) {
                const message = cachedUserFiles.length ? 'No files match your search.' : 'No files stored yet. Upload a file above.';
                tbody.innerHTML = `<tr><td colspan="5" style="text-align:center;color:var(--text-muted);">${message}</td></tr>`;
                return;
            }

            tbody.replaceChildren();
            files.forEach(file => {
                const row = document.createElement('tr');
                const values = [
                    `#${file.file_id}`,
                    file.original_name || 'Unnamed file',
                    file.file_type || 'unknown',
                    `${((Number(file.file_size) || 0) / 1024).toFixed(1)} KB`
                ];

                values.forEach((value, index) => {
                    const cell = document.createElement('td');
                    if (index === 1) {
                        const name = document.createElement('strong');
                        name.textContent = value;
                        cell.appendChild(name);
                    } else if (index === 2) {
                        const badge = document.createElement('span');
                        badge.className = 'badge badge-blue';
                        badge.textContent = value;
                        cell.appendChild(badge);
                    } else {
                        cell.textContent = value;
                    }
                    row.appendChild(cell);
                });

                const actions = document.createElement('td');
                [
                    ['View', 'fa-eye', () => previewFile(Number(file.file_id)), 'btn-secondary'],
                    ['Download', 'fa-download', () => downloadFile(Number(file.file_id)), 'btn-secondary'],
                    ['Delete', 'fa-trash', () => deleteFile(Number(file.file_id)), 'btn-danger']
                ].forEach(([label, iconName, handler, style]) => {
                    const button = document.createElement('button');
                    button.className = `btn ${style} btn-sm`;
                    button.type = 'button';
                    button.style.marginRight = '4px';
                    const icon = document.createElement('i');
                    icon.className = `fa-solid ${iconName}`;
                    icon.setAttribute('aria-hidden', 'true');
                    button.append(icon, document.createTextNode(` ${label}`));
                    button.addEventListener('click', handler);
                    actions.appendChild(button);
                });
                row.appendChild(actions);
                tbody.appendChild(row);
            });
        }

        async function downloadFile(fileId) {
            const res = await apiCall({action: 'DOWNLOAD_START', file_id: fileId});
            if(res.status === 'success' && res.file_data) {
                const byteCharacters = atob(res.file_data);
                const byteNumbers = new Array(byteCharacters.length);
                for (let i = 0; i < byteCharacters.length; i++) {
                    byteNumbers[i] = byteCharacters.charCodeAt(i);
                }
                const byteArray = new Uint8Array(byteNumbers);
                const blob = new Blob([byteArray]);
                const link = document.createElement('a');
                link.href = URL.createObjectURL(blob);
                link.download = res.filename || `file_${fileId}`;
                document.body.appendChild(link);
                link.click();
                document.body.removeChild(link);
            } else {
                alert(res.message || 'Download failed');
            }
        }

        async function previewFile(fileId) {
            document.getElementById('modal-filename').innerText = `File #${fileId}`;
            document.getElementById('modal-content').innerText = 'Loading preview...';
            document.getElementById('modal-preview').style.display = 'flex';

            const res = await apiCall({action: 'DOWNLOAD_START', file_id: fileId});
            if(res.status === 'success' && res.file_data) {
                document.getElementById('modal-filename').innerText = res.filename || `File #${fileId}`;
                const ext = (res.file_type || '').toLowerCase();
                const container = document.getElementById('modal-content');

                // 1. Image Preview
                if(['png', 'jpg', 'jpeg', 'gif', 'svg', 'webp', 'bmp', 'ico'].includes(ext)) {
                    container.innerHTML = `<div style="text-align:center;"><img src="data:image/${ext};base64,${res.file_data}" style="max-width: 100%; max-height: 450px; border-radius: 6px;"></div>`;
                } 
                // 2. Audio Player (Universal HTML5 Audio)
                else if(['mp3', 'wav', 'ogg', 'flac', 'm4a', 'aac', 'opus'].includes(ext)) {
                    const audioMime = ext === 'mp3' ? 'mpeg' : ext;
                    container.innerHTML = `
                        <div style="text-align: center; padding: 20px 10px;">
                            <i class="fa-solid fa-music" style="font-size: 48px; color: var(--accent); margin-bottom: 16px;"></i>
                            <div style="font-weight: 700; margin-bottom: 14px;">${res.filename}</div>
                            <audio controls autoplay style="width: 100%;">
                                <source src="data:audio/${audioMime};base64,${res.file_data}" type="audio/${audioMime}">
                                Your browser does not support audio playback.
                            </audio>
                        </div>
                    `;
                }
                // 3. Video Player (Universal HTML5 Video)
                else if(['mp4', 'webm', 'ogv', 'mov'].includes(ext)) {
                    container.innerHTML = `
                        <div style="text-align: center;">
                            <video controls autoplay style="max-width: 100%; max-height: 420px; border-radius: 6px;">
                                <source src="data:video/${ext};base64,${res.file_data}" type="video/${ext}">
                                Your browser does not support video playback.
                            </video>
                        </div>
                    `;
                }
                // 4. PDF Document Viewer
                else if(ext === 'pdf') {
                    container.innerHTML = `<iframe src="data:application/pdf;base64,${res.file_data}" style="width: 100%; height: 460px; border: none; border-radius: 6px;"></iframe>`;
                }
                // 5. Code & Text Files
                else {
                    try {
                        const decoded = atob(res.file_data);
                        container.innerHTML = `<pre style="white-space: pre-wrap; word-break: break-all; font-family: monospace; font-size: 12px; background: #0f172a; color: #38bdf8; padding: 14px; border-radius: 6px; max-height: 420px; overflow-y: auto;">${escapeHtml(decoded)}</pre>`;
                    } catch(e) {
                        container.innerHTML = `
                            <div style="text-align: center; padding: 20px;">
                                <i class="fa-solid fa-file-binary" style="font-size: 40px; color: var(--text-muted); margin-bottom: 12px;"></i>
                                <p style="color: var(--text-secondary); font-size: 13px;">Binary File (${res.file_type.toUpperCase()} - ${(res.file_size/1024).toFixed(1)} KB)</p>
                                <button class="btn btn-primary btn-sm" style="margin-top: 14px; width: auto;" onclick="downloadFile(${fileId})"><i class="fa-solid fa-download"></i> Download to View</button>
                            </div>
                        `;
                    }
                }
            } else {
                document.getElementById('modal-content').innerText = res.message || 'Could not load preview.';
            }
        }

        function closeModal() {
            const container = document.getElementById('modal-content');
            if(container) container.innerHTML = '';
            const modal = document.getElementById('modal-preview');
            if(modal) modal.style.display = 'none';
        }

        function escapeHtml(text) {
            return text.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#039;");
        }

        async function deleteFile(fileId) {
            if(!confirm('Are you sure you want to delete this file?')) return;
            const res = await apiCall({action: 'DELETE_FILE', file_id: fileId});
            if(res.status === 'success') {
                loadUserFiles();
            } else {
                alert(res.message || 'Delete failed.');
            }
        }

        /* -------------------------------------------------------------
           USER PROFILE VIEW
        ------------------------------------------------------------- */
        function loadProfile() {
            document.getElementById('prof-username').innerText = currentUser || '-';
            document.getElementById('prof-userid').innerText = currentUserId || '-';
            document.getElementById('prof-path').innerText = `./storage/user_${currentUserId}`;
        }

        /* -------------------------------------------------------------
           ADMIN STORAGE DONUT CHART & DASHBOARD
        ------------------------------------------------------------- */
        async function loadAdminDashboard() {
            const usersRes = await apiCall({action: 'ADMIN_GET_USERS'});
            const filesRes = await apiCall({action: 'ADMIN_GET_ALL_FILES'});

            const userMap = {};
            const storageMap = {};

            if(usersRes.users) {
                document.getElementById('admin-stat-users').innerText = `${usersRes.users.length} Users`;
                usersRes.users.forEach(u => {
                    userMap[u.user_id] = u.username;
                    storageMap[u.username] = 0; // Initialize 0 KB
                });
            }

            let totalBytes = 0;
            let totalFiles = 0;

            if(filesRes.files) {
                totalFiles = filesRes.files.length;
                filesRes.files.forEach(f => {
                    totalBytes += (f.file_size || 0);
                    const uname = userMap[f.user_id] || `User #${f.user_id}`;
                    storageMap[uname] = (storageMap[uname] || 0) + (f.file_size || 0);
                });
            }

            document.getElementById('admin-stat-files').innerText = `${totalFiles} Files`;
            document.getElementById('admin-stat-size').innerText = `${(totalBytes / 1024).toFixed(1)} KB`;

            // Prepare Data for Donut Chart
            const labels = [];
            const dataInKB = [];

            for(const [uname, bytes] of Object.entries(storageMap)) {
                labels.push(uname);
                dataInKB.push(parseFloat((bytes / 1024).toFixed(2)));
            }

            const ctx = document.getElementById('storageDonutChart').getContext('2d');
            if(donutChartInstance) donutChartInstance.destroy();

            donutChartInstance = new Chart(ctx, {
                type: 'doughnut',
                data: {
                    labels: labels,
                    datasets: [{
                        data: dataInKB,
                        backgroundColor: ['#2563eb', '#10b981', '#6b5ebd', '#f5803e', '#ef4444', '#14b8a6'],
                        borderWidth: 2,
                        borderColor: '#ffffff'
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: { position: 'bottom' },
                        tooltip: {
                            callbacks: {
                                label: function(context) {
                                    return ` ${context.label}: ${context.parsed} KB`;
                                }
                            }
                        }
                    },
                    cutout: '68%'
                }
            });
        }

        /* -------------------------------------------------------------
           ADMIN METADATA, DSA & LOGS FUNCTIONS
        ------------------------------------------------------------- */
        async function loadAdminUsers() {
            const res = await apiCall({action: 'ADMIN_GET_USERS'});
            const tbody = document.getElementById('admin-users-tbody');
            tbody.innerHTML = '';
            if(res.users) {
                res.users.forEach(u => {
                    const actionBtn = u.user_id === 999 
                        ? `<span style="color: var(--text-muted); font-size: 11px;">System Protected</span>`
                        : `<button class="btn btn-danger btn-sm" style="padding: 4px 8px; font-size: 11px;" onclick="adminDeleteUser(${u.user_id}, '${u.username}')"><i class="fa-solid fa-trash"></i> Delete</button>`;
                    tbody.innerHTML += `
                        <tr>
                            <td>#${u.user_id}</td>
                            <td><strong>${u.username}</strong></td>
                            <td><span class="badge ${u.user_id === 999 ? 'badge-purple' : 'badge-green'}">${u.user_id === 999 ? 'Admin' : 'Active User'}</span></td>
                            <td>${actionBtn}</td>
                        </tr>
                    `;
                });
            }
        }

        async function adminDeleteUser(userId, username) {
            if(!confirm(`Are you sure you want to permanently delete user "${username}" (ID: #${userId})?\nAll files belonging to this user will be removed from disk and database immediately.`)) {
                return;
            }
            const res = await apiCall({
                action: 'ADMIN_DELETE_USER',
                session_token: currentUserToken,
                target_user_id: userId
            });
            if(res.status === 'success') {
                alert(`User "${username}" and all associated files deleted successfully.`);
                loadAdminUsers();
                loadAdminFiles();
                loadAdminDashboard();
            } else {
                alert(res.message || "Failed to delete user.");
            }
        }

        async function loadAdminFiles() {
            const res = await apiCall({action: 'ADMIN_GET_ALL_FILES'});
            const tbody = document.getElementById('admin-files-tbody');
            tbody.innerHTML = '';
            if(res.files) {
                res.files.forEach(f => {
                    tbody.innerHTML += `
                        <tr>
                            <td>#${f.file_id}</td>
                            <td>User #${f.user_id}</td>
                            <td><strong>${f.original_name}</strong></td>
                            <td style="font-family: monospace; color: var(--text-muted);">${f.stored_name}</td>
                            <td>${(f.file_size / 1024).toFixed(1)} KB</td>
                            <td>${f.created_at || '-'}</td>
                            <td><span class="badge badge-purple"><i class="fa-solid fa-lock"></i> Restricted</span></td>
                        </tr>
                    `;
                });
            }
        }

        async function loadAdminDSAMetrics() {
            const res = await apiCall({action: 'DSA_STATS'});
            if(res.dynamic_array && document.getElementById('dsa-array')) document.getElementById('dsa-array').innerText = JSON.stringify(res.dynamic_array, null, 2);
            if(res.linked_list && document.getElementById('dsa-list')) document.getElementById('dsa-list').innerText = JSON.stringify(res.linked_list, null, 2);
            if(res.undo_stack && document.getElementById('dsa-stack')) document.getElementById('dsa-stack').innerText = JSON.stringify(res.undo_stack, null, 2);
            if(res.request_queue && document.getElementById('dsa-queue')) document.getElementById('dsa-queue').innerText = JSON.stringify(res.request_queue, null, 2);
            if(res.hash_table && document.getElementById('dsa-hash')) document.getElementById('dsa-hash').innerText = JSON.stringify(res.hash_table, null, 2);
            if(res.tree_hierarchy && document.getElementById('dsa-tree')) document.getElementById('dsa-tree').innerText = JSON.stringify(res.tree_hierarchy, null, 2);
        }

        async function loadAdminAuditLogs() {
            const res = await apiCall({action: 'ADMIN_GET_AUDIT_LOGS'});
            const tbody = document.getElementById('admin-logs-tbody');
            tbody.innerHTML = '';
            if(res.logs) {
                res.logs.forEach(l => {
                    tbody.innerHTML += `
                        <tr>
                            <td>#${l.log_id || '-'}</td>
                            <td>User #${l.user_id}</td>
                            <td><strong>${l.action}</strong></td>
                            <td>#${l.target_file_id}</td>
                            <td><span class="badge badge-green">${l.status}</span></td>
                            <td>${l.timestamp ? new Date(l.timestamp).toLocaleString() : 'Not Available'}</td>
                        </tr>
                    `;
                });
            } else {
                tbody.innerHTML = `<tr><td colspan="6" style="text-align: center; color: var(--text-muted);">No activity logs recorded yet.</td></tr>`;
            }
        }
    </script>
</body>
</html>
"""

def send_server(payload):
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    with socket.create_connection((SERVER_HOST, SERVER_PORT), timeout=5) as sock:
        sock.sendall(data)
        sock.shutdown(socket.SHUT_WR)
        chunks = []
        while True:
            chunk = sock.recv(65536)
            if not chunk:
                break
            chunks.append(chunk)
    return json.loads(b"".join(chunks).decode("utf-8"))

@app.route("/")
def index():
    return render_template_string(PAGE)

@app.route("/api", methods=["POST"])
def api():
    payload = request.get_json(silent=True) or {}
    try:
        result = send_server(payload)
        return jsonify(result)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        return jsonify({"status": "error", "message": f"Could not reach CipherCloud server at {SERVER_HOST}:{SERVER_PORT}: {exc}"}), 503

if __name__ == "__main__":
    print("CipherCloud web frontend: http://127.0.0.1:5000")
    app.run(host="0.0.0.0", port=5000, debug=False)
