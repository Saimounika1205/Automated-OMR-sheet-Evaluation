import streamlit as st
import pandas as pd
from PIL import Image
import requests
import base64
from io import BytesIO


# Add this block of code at the top of your script
st.markdown("""
<style>
/* Change the primary button's background and text color */
div.stButton > button:first-child {
    background-color: #def1f4ff; /* Example: a specific background color */
    color: black; /* Example: white text color */
}

/* Change the button's color on hover */
div.stButton > button:first-child:hover {
    background-color: 367D8A; /* Slightly darker shade */
    border-color: #2b3956;
}

/* Change the button's color when it is clicked */
div.stButton > button:first-child:active {
    background-color: #367D8A; /* A slightly lighter shade */
    border-color: #5d7ca6;
}
</style>
""", unsafe_allow_html=True)

# ... The rest of your existing Streamlit code ...
# =========================
# PAGE CONFIG
# =========================
st.set_page_config(
    page_title="Automated OMR Evaluation",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.title("📊 Innomatics OMR Evaluation System")
st.write("""
Welcome! Upload OMR sheets captured via mobile camera to automatically evaluate
per-subject and total scores.
""")

# =========================
# SIDEBAR
# =========================
st.sidebar.header("Settings")

# Select exam version
exam_version = st.sidebar.selectbox(
    "Select Exam Version",
    options=["A", "B"]
)

# Upload multiple OMR sheets
uploaded_files = st.sidebar.file_uploader(
    "Upload OMR Sheets (JPG/PNG)", 
    type=["jpg", "jpeg", "png"], 
    accept_multiple_files=True
)

# Button to start evaluation
evaluate_button = st.sidebar.button("Evaluate Sheets")

# =========================
# MAIN PANEL
# =========================
if uploaded_files:
    st.subheader("Uploaded Sheets")
    for file in uploaded_files:
        st.image(file, caption=file.name, width=250)

# Placeholder for results
results_placeholder = st.empty()

# =========================
# CORRECTED PROCESSING FUNCTION
# =========================
# The function should return the response object
def send_to_fastapi(image, exam_version):
    buffered = BytesIO()
    image.save(buffered, format="PNG")
    img_str = base64.b64encode(buffered.getvalue()).decode("utf-8")
    
    payload = {
        "exam_version": exam_version,
        "image": img_str
    }
    
    response = requests.post("http://localhost:8000/evaluate_omr", json=payload)
    return response

# =========================
# CORRECTED EVALUATION LOGIC
# =========================
# ... (your existing Streamlit code) ...

if evaluate_button and uploaded_files:
    status_placeholder = st.empty()
    status_placeholder.info("Processing sheets via FastAPI... ⏳")
    all_results = []

    for file in uploaded_files:
        image = Image.open(file)
        
        # Call the function and get the response object
        response = send_to_fastapi(image, exam_version)
        
        # Process the response here
        if response.status_code == 200:
            st.success(f"Successfully processed {file.name}!")
            fastapi_data = response.json()
            
            # Access the nested subject scores and the total score
            subject_scores = fastapi_data.get("subject_scores", {})
            total_score = fastapi_data.get("total_score", 0)
            
            # Create a dictionary to hold the student's data
            student_data = {
                "Student": file.name,
                "Python": subject_scores.get("Python", 0), 
                "Data analytics": subject_scores.get("Data Analytics", 0),
                "MYSQL": subject_scores.get("MYSQL", 0),
                "POWER BI": subject_scores.get("POWER BI", 0),
                "Statistics": subject_scores.get("Statistics", 0),
                "Total": total_score,
            }
            all_results.append(student_data)
        else:
            st.error(f"Error processing {file.name}: {response.json()}")

    if all_results:
        df_results = pd.DataFrame(all_results)
        
        # Display results
        results_placeholder.subheader("Evaluation Results")
        results_placeholder.dataframe(df_results)
        
        # =========================
        # ADD GRAPH GENERATION CODE HERE
        # =========================
        st.subheader("Total Score Bar Chart")
        
        # Create a simple bar chart of total scores
        st.bar_chart(df_results, x="Student", y="Total", color="#367D8A")
        
        st.subheader("Scores by Subject")
        
        # Melt the dataframe for plotting
        df_subjects = df_results.melt(
            id_vars="Student",
            value_vars=["Python", "Data analytics", "MYSQL", "POWER BI", "Statistics"],
            var_name="Subject",
            value_name="Score"
        )
        
        # Create a bar chart showing subject-wise scores for each student
        st.line_chart(df_subjects, x="Subject", y="Score", color="#367D8A")

        # =========================
        
        # Download as CSV
        csv = df_results.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="📥 Download Results as CSV",
            data=csv,
            file_name="omr_results.csv",
            mime="text/csv"
        )
    
    if all_results:
        status_placeholder.success("Evaluation completed! ✅")
    else:
        status_placeholder.empty()
elif evaluate_button:
    st.warning("Please upload at least one OMR sheet.")