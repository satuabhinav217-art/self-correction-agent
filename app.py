import streamlit as st
import requests
import os
# 1. Page Layout Configuration
st.set_page_config(
    page_title="Self-Correction Coding Agent Dashboard",
    page_icon="🤖",
    layout="wide"
)

# 2. Sidebar Component (API Key Management & File Uploader)
with st.sidebar:
    st.header("🔑 Authentication & Data")
    st.markdown("---")
    
    # Secure password-style input widget for runtime API keys
    user_api_key = st.text_input(
        "Enter Gemini API Key:",
        type="password",
        placeholder="AIzaSy...",
        help="If left blank, the backend server will fall back to its local system environment variables."
    )
    
    st.markdown("---")
    st.header("📁 Context Upload")
    
    # File uploader widget allowing external text, log, or data files
    uploaded_file = st.file_uploader(
        "Attach reference file data (Optional):",
        type=["txt", "log", "csv", "json"],
        help="Upload standard text logs or small source datasets for the agent to inspect."
    )
    
    if uploaded_file is not None:
        st.success(f"📎 Packed context file: {uploaded_file.name}")

# 3. Main Stage Layout Layer
st.title("🤖 LangGraph Self-Correcting Execution Engine")
st.markdown(
    "Submit a programmatic task payload below. Your request will stream over local networks "
    "to the FastAPI backend, launching runtime compilation nodes inside an isolated memory loop."
)
st.markdown("---")

# Split the workspace into an entry panel and an analytics results panel
col1, col2 = st.columns([2, 3])

with col1:
    st.subheader("⚙️ Agent Directive Settings")
    
    # Default instruction block template
    task_input = st.text_area(
        "Enter Coding Task Description:",
        value='We have a list of raw data strings: items = ["10", "abc", "20", "30.5"]. Loop through them, '
              'convert valid entries to numbers, calculate their total sum, and print it. Do not import modules.',
        height=180
    )
    
    # Dynamic runtime constraint adjustment slider
    max_retries_input = st.slider("Max Allowed Correction Cycles:", min_value=1, max_value=5, value=3)
    
    # Core system run trigger block
    trigger_btn = st.button("🚀 Execute Sandbox Loop", use_container_width=True)

with col2:
    st.subheader("🖥️ Execution Output & Reports")
    
    if trigger_btn:
        if not task_input.strip():
            st.error("Please enter a clear instruction prompt before executing the agent.")
        else:
            # Handle reading raw string content if a file was attached in the sidebar
            file_context = ""
            if uploaded_file is not None:
                try:
                    file_context = f"\n\n[Attached File Content from {uploaded_file.name}]:\n" + uploaded_file.read().decode("utf-8")
                except Exception as e:
                    st.error(f"Failed to read context file data: {str(e)}")
            
            # Construct dictionary payload, embedding any uploaded text files into the prompt string boundary
            payload = {
                "task_description": task_input + file_context,
                "max_retries": max_retries_input
            }
            
            # Forward the user's manual API key if provided via the sidebar input
            headers = {}
            if user_api_key.strip():
                headers["Authorization"] = f"Bearer {user_api_key}"
            
            with st.spinner("Invoking LangGraph pipeline nodes... Compiling feedback trace logs..."):
                try:
                    # Fire network POST request across localhost socket gates
                   
                    backend_host = os.getenv("BACKEND_URL", "http://127.0.0.1:8000")
                    response = requests.post(f"{backend_host}/v1/audit", json=payload, headers=headers)
                    
                    if response.status_code == 200:
                        data = response.json()
                        
                        # Process conditional success outcomes returned across the wire
                        if data["success"]:
                            st.success(f"✅ Success! Target metrics reached in {data['attempts_used']} iteration pass(es).")
                        else:
                            st.error(f"🚨 Max boundaries reached. Agent timed out after {data['attempts_used']} execution passes.")
                        
                        # Multi-Tab Layout View Canvas for neat data display
                        tab1, tab2, tab3 = st.tabs(["📊 Captured Stdout", "🐍 Final Generated Script", "⚠️ Traceback Diagnostics"])
                        
                        with tab1:
                            st.markdown("### 🖥️ Sandboxed Standard Console Output:")
                            st.code(data["stdout"] if data["stdout"] else "[No standard console output captured]", language="plaintext")
                        
                        with tab2:
                            st.markdown("### 📝 Fully Executable Python Code Script:")
                            st.code(data["generated_code"] if data["generated_code"] else "# No code script generated", language="python")
                        
                        with tab3:
                            st.markdown("### 🛠️ Runtime Exception Traceback Log History:")
                            if data["traceback"]:
                                st.code(data["traceback"], language="plaintext")
                            else:
                                st.success("Clear run trace! No internal exception anomalies caught during final execution.")
                                
                    else:
                        st.error(f"Backend Server Error Gateway Interruption ({response.status_code}): {response.text}")
                        
                except requests.exceptions.ConnectionError:
                    st.error(
                        "🔌 Connection Interrupted! Your Streamlit frontend dashboard layer is unable to route requests. "
                        "Please verify that your FastAPI backend service is actively running `python main.py` in a separate terminal layout."
                    )
    else:
        st.info("Adjust your pipeline parameters on the left and trigger the sandbox execution button to observe live output streams.")