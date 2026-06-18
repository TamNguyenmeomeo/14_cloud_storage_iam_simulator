# ☁️🔐 Cloud Storage & IAM Simulator

[![Python CI](https://github.com/TamNguyenmeomeo/14_cloud_storage_iam_simulator/actions/workflows/ci.yml/badge.svg)](https://github.com/TamNguyenmeomeo/14_cloud_storage_iam_simulator/actions/workflows/ci.yml)

A hands-on simulation of **AWS S3-compatible Cloud Object Storage** and **Identity & Access Management (IAM)**, running 100% locally using **MinIO** + **Docker**. Interact with buckets and files through a polished **Streamlit** dashboard while enforcing role-based access control policies.

> **Portfolio goal**: Demonstrate Cloud Storage, IAM Policy design, and secure access control concepts — without needing a real AWS account.

---

## 🌟 Features

| Feature | Description |
|---|---|
| **MinIO Local S3 Server** | Docker-based S3-compatible server. Works with real `boto3` AWS SDK calls |
| **Bucket Management** | Create / Delete buckets with role permission enforcement |
| **Object Management** | Upload, Download, Delete files — blocked by IAM policy if unauthorized |
| **IAM Role Simulation** | 3 roles: `Admin` (full access), `Developer` (read/write), `ReadOnly` (view only) |
| **IAM Policy Viewer** | Side-by-side JSON policy comparison tab — mimics real AWS Console |
| **Bilingual UI** | English & Vietnamese support |

---

## 🏗️ Architecture

```mermaid
graph LR
    Browser["🌐 Streamlit UI\n(localhost:8501)"] --> App["app.py\nIAM Enforcement Layer"]
    App -->|boto3 S3 API| MinIO["🗄️ MinIO Server\n(localhost:9000)"]
    App -->|Read JSON| Policies["📋 IAM Policies\nadmin / developer / readonly"]
    MinIO -.->|"Docker Volume\n(persistent)"| Disk[(Local Disk)]
```

---

## 🛠️ Requirements

- [Docker Desktop](https://www.docker.com/products/docker-desktop/)
- Python 3.9+

---

## 🚀 Quick Start

### Step 1: Start MinIO (local Cloud Storage)
```bash
docker compose up -d
```
- **MinIO Console**: `http://localhost:9001` — user: `minioadmin` / pass: `minioadmin123`
- **S3 API endpoint**: `http://localhost:9000`

### Step 2: Install Python dependencies
```bash
pip install -r requirements.txt
```

### Step 3: Launch the IAM Dashboard
```bash
streamlit run app.py
```
Opens at: `http://localhost:8501`

---

## 🔐 IAM Roles & Permissions

| Permission | Admin | Developer | ReadOnly |
|---|:---:|:---:|:---:|
| List Buckets & Objects | ✅ | ✅ | ✅ |
| Download Files | ✅ | ✅ | ✅ |
| Upload Files | ✅ | ✅ | ❌ |
| Create Buckets | ✅ | ❌ | ❌ |
| Delete Buckets | ✅ | ❌ | ❌ |
| Delete Objects | ✅ | ✅ | ❌ |

---

## 📁 Project Structure

```
14_cloud_storage_iam_simulator/
├── .github/workflows/ci.yml    # GitHub Actions CI
├── app.py                      # Streamlit UI + IAM enforcement
├── storage_manager.py          # boto3 MinIO integration module
├── iam_policies/
│   ├── admin_policy.json
│   ├── developer_policy.json
│   └── readonly_policy.json
├── tests/
│   └── test_iam.py             # Unit tests for IAM logic
├── docker-compose.yml          # MinIO server setup
├── requirements.txt
└── .env.example                # Environment variable template
```

---

## 🧪 Running Tests

```bash
pip install pytest
pytest tests/ -v
```

---

## ⚙️ Environment Variables

Copy `.env.example` to `.env` and fill in your values:
```bash
cp .env.example .env
```
