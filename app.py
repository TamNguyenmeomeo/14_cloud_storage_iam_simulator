import json
import streamlit as st
import pandas as pd
from datetime import datetime
from storage_manager import (
    IAM_ROLES, check_minio_connection, list_buckets, create_bucket,
    delete_bucket, list_objects, upload_file, download_file, delete_object,
)

# ── Page Config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Cloud Storage & IAM Simulator",
    page_icon="☁️",
    layout="wide",
)

# ── Custom CSS – Dark Glassmorphism ──────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&display=swap');
html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
.stApp { background: linear-gradient(135deg, #0f0c29, #1a1a4e, #0f3460); min-height: 100vh; }
.glass-card {
    background: rgba(255,255,255,0.05);
    border: 1px solid rgba(255,255,255,0.1);
    border-radius: 16px; padding: 20px; margin-bottom: 16px;
    backdrop-filter: blur(10px);
}
.role-badge {
    display: inline-block; padding: 4px 14px; border-radius: 20px;
    font-weight: 600; font-size: 13px; margin-left: 8px;
}
.role-Admin    { background: linear-gradient(90deg,#f093fb,#f5576c); color: white; }
.role-Developer{ background: linear-gradient(90deg,#4facfe,#00f2fe); color: #111; }
.role-ReadOnly { background: linear-gradient(90deg,#43e97b,#38f9d7); color: #111; }
.perm-ok  { color: #43e97b; font-weight: 700; }
.perm-no  { color: #f5576c; font-weight: 700; }
</style>
""", unsafe_allow_html=True)

# ── Language ──────────────────────────────────────────────────────────────────
LANG = {
    "en": {
        "title": "☁️ Cloud Storage & IAM Simulator",
        "subtitle": "Simulate AWS S3-compatible storage with role-based access control — running 100% locally via MinIO & Docker.",
        "role_label": "🔐 Select IAM Role",
        "tab_buckets": "🪣 Buckets",
        "tab_objects": "📄 Objects",
        "tab_policy":  "📋 IAM Policy Viewer",
        "status_ok":   "✅ MinIO Connected",
        "status_err":  "❌ MinIO Offline — run: docker compose up -d",
    },
    "vi": {
        "title": "☁️ Mô phỏng Cloud Storage & IAM",
        "subtitle": "Giả lập lưu trữ tương thích AWS S3 với phân quyền theo vai trò — chạy 100% cục bộ qua MinIO & Docker.",
        "role_label": "🔐 Chọn Vai trò IAM",
        "tab_buckets": "🪣 Quản lý Bucket",
        "tab_objects": "📄 Quản lý Object",
        "tab_policy":  "📋 Xem IAM Policy",
        "status_ok":   "✅ Đã kết nối MinIO",
        "status_err":  "❌ MinIO chưa chạy — thực hiện: docker compose up -d",
    },
}

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### 🌐 Language / Ngôn ngữ")
    lang = st.selectbox("", ["English", "Tiếng Việt"], label_visibility="collapsed")
    L = LANG["vi"] if lang == "Tiếng Việt" else LANG["en"]

    st.markdown("---")
    st.markdown(f"### {L['role_label']}")
    role = st.selectbox("", list(IAM_ROLES.keys()), label_visibility="collapsed")
    badge_cls = f"role-{role}"
    st.markdown(f"Active role: <span class='role-badge {badge_cls}'>{role}</span>", unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("### 🔒 Permissions Matrix")
    perms = IAM_ROLES[role]
    for perm, allowed in perms.items():
        icon = "<span class='perm-ok'>✔</span>" if allowed else "<span class='perm-no'>✘</span>"
        label = perm.replace("can_", "").replace("_", " ").title()
        st.markdown(f"{icon} **{label}**", unsafe_allow_html=True)

    st.markdown("---")
    minio_ok = check_minio_connection()
    if minio_ok:
        st.success(L["status_ok"])
    else:
        st.error(L["status_err"])

# ── Main ──────────────────────────────────────────────────────────────────────
st.markdown(f"<h1 style='color:white'>{L['title']}</h1>", unsafe_allow_html=True)
st.markdown(f"<p style='color:rgba(255,255,255,0.6)'>{L['subtitle']}</p>", unsafe_allow_html=True)
st.markdown("---")

if not minio_ok:
    st.warning("⚠️ MinIO is not running. Please start it with `docker compose up -d` and refresh.")
    st.stop()

tab1, tab2, tab3 = st.tabs([L["tab_buckets"], L["tab_objects"], L["tab_policy"]])

# ── TAB 1: Buckets ────────────────────────────────────────────────────────────
with tab1:
    col_left, col_right = st.columns([1, 1])

    with col_left:
        st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
        st.subheader("📋 Existing Buckets")
        buckets = list_buckets()
        if buckets:
            df = pd.DataFrame([{
                "Bucket Name": b["Name"],
                "Created": b["CreationDate"].strftime("%Y-%m-%d %H:%M"),
            } for b in buckets])
            st.dataframe(df, use_container_width=True, hide_index=True)
        else:
            st.info("No buckets found. Create one →")
        st.markdown("</div>", unsafe_allow_html=True)

    with col_right:
        st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
        st.subheader("➕ Create Bucket")
        new_bucket = st.text_input("Bucket name (lowercase, no spaces)", placeholder="my-test-bucket")
        if st.button("Create Bucket", use_container_width=True):
            if new_bucket:
                ok, msg = create_bucket(new_bucket.strip(), role)
                (st.success if ok else st.error)(msg)
                st.rerun()
            else:
                st.warning("Please enter a bucket name.")

        st.subheader("🗑️ Delete Bucket")
        bucket_names = [b["Name"] for b in list_buckets()]
        del_bucket = st.selectbox("Select bucket to delete", bucket_names) if bucket_names else None
        if st.button("Delete Bucket", use_container_width=True) and del_bucket:
            ok, msg = delete_bucket(del_bucket, role)
            (st.success if ok else st.error)(msg)
            st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)

# ── TAB 2: Objects ────────────────────────────────────────────────────────────
with tab2:
    bucket_names = [b["Name"] for b in list_buckets()]
    if not bucket_names:
        st.info("Create a bucket first in the Buckets tab.")
    else:
        selected_bucket = st.selectbox("📦 Select bucket", bucket_names)

        col_a, col_b = st.columns([1, 1])
        with col_a:
            st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
            st.subheader(f"📄 Objects in `{selected_bucket}`")
            objects = list_objects(selected_bucket)
            if objects:
                df_obj = pd.DataFrame([{
                    "File Name": o["Key"],
                    "Size (KB)": round(o["Size"] / 1024, 2),
                    "Last Modified": o["LastModified"].strftime("%Y-%m-%d %H:%M"),
                } for o in objects])
                st.dataframe(df_obj, use_container_width=True, hide_index=True)

                dl_key = st.selectbox("Select file to download", [o["Key"] for o in objects])
                if st.button("⬇️ Download", use_container_width=True):
                    ok, data = download_file(selected_bucket, dl_key, role)
                    if ok:
                        st.download_button("💾 Save file", data=data, file_name=dl_key)
                    else:
                        st.error(data)

                del_key = st.selectbox("Select file to delete", [o["Key"] for o in objects], key="del_key")
                if st.button("🗑️ Delete Object", use_container_width=True):
                    ok, msg = delete_object(selected_bucket, del_key, role)
                    (st.success if ok else st.error)(msg)
                    st.rerun()
            else:
                st.info("Bucket is empty. Upload a file →")
            st.markdown("</div>", unsafe_allow_html=True)

        with col_b:
            st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
            st.subheader("⬆️ Upload File")
            uploaded = st.file_uploader("Choose a file to upload")
            if uploaded and st.button("Upload to Bucket", use_container_width=True):
                ok, msg = upload_file(selected_bucket, uploaded.getvalue(), uploaded.name, role)
                (st.success if ok else st.error)(msg)
                st.rerun()
            st.markdown("</div>", unsafe_allow_html=True)

# ── TAB 3: IAM Policy Viewer ──────────────────────────────────────────────────
with tab3:
    import os
    st.subheader("📋 IAM Policy JSON Viewer")
    st.write("Compare the permission structure of each IAM role in AWS Policy JSON format.")
    policy_files = {
        "Admin":     "iam_policies/admin_policy.json",
        "Developer": "iam_policies/developer_policy.json",
        "ReadOnly":  "iam_policies/readonly_policy.json",
    }
    cols = st.columns(3)
    for i, (role_name, fpath) in enumerate(policy_files.items()):
        with cols[i]:
            st.markdown(f"<div class='glass-card'>", unsafe_allow_html=True)
            badge_cls = f"role-{role_name}"
            st.markdown(f"<span class='role-badge {badge_cls}'>{role_name}</span>", unsafe_allow_html=True)
            if os.path.exists(fpath):
                with open(fpath) as f:
                    st.code(json.dumps(json.load(f), indent=2), language="json")
            st.markdown("</div>", unsafe_allow_html=True)
