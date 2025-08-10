import streamlit as st
import requests
import json
import os

# ---------- PAGE CONFIG ----------
st.set_page_config(page_title="Mini Postman", page_icon="", layout="wide")

# ---------- STORAGE ----------
COLLECTION_FILE = "collections.json"

if os.path.exists(COLLECTION_FILE):
    with open(COLLECTION_FILE, "r") as f:
        collections = json.load(f)
else:
    collections = {}

# ---------- SIDEBAR ----------
st.sidebar.markdown("##  Saved Requests")
if collections:
    selected = st.sidebar.selectbox("Select a saved request", list(collections.keys()))
    if st.sidebar.button(" Load Request"):
        req = collections[selected]
        st.session_state["method"] = req["method"]
        st.session_state["url"] = req["url"]
        st.session_state["headers"] = json.dumps(req["headers"], indent=2)
        st.session_state["body"] = json.dumps(req["body"], indent=2)
else:
    st.sidebar.info("No saved requests yet.")

# ---------- MAIN HEADER ----------
st.markdown(
    """
    <h1 style='text-align:center; color:#ff4b4b;'> Mini Postman</h1>
    <p style='text-align:center; color:gray;'>
    A lightweight API testing tool built with Streamlit
    </p>
    """,
    unsafe_allow_html=True
)
st.markdown("---")

# ---------- REQUEST SECTION ----------
st.markdown("###  Request Builder")

col1, col2 = st.columns([1, 3])
method = col1.selectbox("Method", ["GET", "POST", "PUT", "DELETE"], key="method")
url = col2.text_input("Request URL", key="url", placeholder="https://api.example.com/data")

tabs = st.tabs([" Headers", " Body"])
with tabs[0]:
    headers_input = st.text_area("Headers (JSON)", value="{}", key="headers", height=150)
with tabs[1]:
    body_input = st.text_area("Body (JSON)", value="{}", key="body", height=200)

# ---------- SEND REQUEST ----------
if st.button(" Send Request", use_container_width=True):
    try:
        headers = json.loads(headers_input)
    except:
        st.error("Invalid JSON in headers.")
        headers = {}

    try:
        body = json.loads(body_input)
    except:
        st.error(" Invalid JSON in body.")
        body = {}

    try:
        if method == "GET":
            response = requests.get(url, headers=headers)
        elif method == "POST":
            response = requests.post(url, headers=headers, json=body)
        elif method == "PUT":
            response = requests.put(url, headers=headers, json=body)
        elif method == "DELETE":
            response = requests.delete(url, headers=headers, json=body)
        else:
            st.error("Unsupported method.")
            response = None

        if response:
            status_color = "green" if 200 <= response.status_code < 300 else "red"
            st.markdown(f"###  Status: <span style='color:{status_color};'>{response.status_code}</span>", unsafe_allow_html=True)

            with st.expander(" Response Headers"):
                st.json(dict(response.headers))

            with st.expander(" Response Body", expanded=True):
                try:
                    st.json(response.json())
                except:
                    st.text(response.text)
    except Exception as e:
        st.error(f" Request failed: {e}")

st.markdown("---")

# ---------- SAVE REQUEST ----------
st.markdown("### Save Request")
save_name = st.text_input("Save as (name)")
if st.button(" Save", use_container_width=True):
    if save_name.strip():
        collections[save_name] = {
            "method": method,
            "url": url,
            "headers": json.loads(headers_input),
            "body": json.loads(body_input)
        }
        with open(COLLECTION_FILE, "w") as f:
            json.dump(collections, f, indent=2)
        st.success(f" Saved request '{save_name}'")
    else:
        st.error(" Please enter a name.")

# ---------- DOWNLOAD POSTMAN COLLECTION ----------
if collections:
    postman_collection = {
        "info": {
            "name": "Mini Postman Collection",
            "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"
        },
        "item": [
            {
                "name": name,
                "request": {
                    "method": data["method"],
                    "header": [{"key": k, "value": v} for k, v in data["headers"].items()],
                    "body": {
                        "mode": "raw",
                        "raw": json.dumps(data["body"], indent=2)
                    },
                    "url": {"raw": data["url"], "host": [data["url"]]}
                }
            }
            for name, data in collections.items()
        ]
    }

    st.download_button(
        label=" Download Postman Collection",
        data=json.dumps(postman_collection, indent=2),
        file_name="collection.json",
        mime="application/json",
        use_container_width=True
    )
