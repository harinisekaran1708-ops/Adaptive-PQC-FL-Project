
import streamlit as st
import pandas as pd
from pathlib import Path

# ============================================================
# ADAPTIVE PQC-FL | INTERACTIVE PROJECT COMMAND CENTRE
# Separate frontend; does not start or modify Flower processes.
# ============================================================

st.set_page_config(
    page_title="Adaptive PQC-FL | Command Centre",
    page_icon="🔐",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ----------------------- Styling -----------------------------
st.markdown("""
<style>
.stApp {
    background-color: #f7f9fc;
    color: #1f2937;
}
.block-container {
    padding-top: 1.5rem;
    padding-bottom: 2rem;
    max-width: 100%;
}
.stApp p,
.stApp label,
.stApp li,
.stMarkdown,
[data-testid="stMetricLabel"],
[data-testid="stMetricValue"] {
    color: #1f2937;
}
.hero {
    padding: 1.4rem 1.6rem;
    border-radius: 18px;
    background: linear-gradient(120deg, #10233f 0%, #174b67 55%, #167d83 100%);
    color: #ffffff;
    margin-bottom: 1rem;
}
.hero h1 {
    margin: 0;
    color: #ffffff;
}
.hero p {
    margin: .45rem 0 0 0;
    color: #eaf5f8;
}
.metric-card {
    border: 1px solid #d5dee8;
    border-radius: 14px;
    padding: 1rem;
    min-height: 105px;
}
.small-muted {
    color: #526174;
    font-size: .88rem;
}
[data-testid="stSidebar"] {
    background-color: #eef2f7;
}
[data-testid="stDataFrame"],
[data-testid="stTable"] {
    max-width: 100%;
}
</style>
""", unsafe_allow_html=True)

# ----------------------- Project knowledge ------------------
PROJECT = {
    "title": "Adaptive Post-Quantum Cryptographic Selection for Resource-Constrained Federated Learning",

    "scenario": "Healthcare / hospitals participating as federated-learning clients",

    "objective": (
        "Demonstrate resource-aware selection of a post-quantum cryptographic "
        "configuration for hospitals participating in federated learning."
    ),

    "problem": (
        "A fixed cryptographic configuration may impose unnecessary computational "
        "overhead on clients with limited resources. The project profiles client "
        "hardware and selects a suitable configuration."
    ),

    "existing": (
        "The existing approach uses a static cryptographic configuration for all "
        "clients without adapting it to their available resources."
    ),

    "proposed": (
        "Each hospital keeps its dataset locally and trains a local model. A "
        "resource-profiling/decision step selects a PQC profile. Flower coordinates "
        "federated rounds and aggregates model updates."
    ),

    "fl": (
        "Federated learning trains across multiple clients without collecting their "
        "raw training data at one central location. Clients train locally and send "
        "model updates for aggregation; the server returns the updated global model."
    ),

    "hardware": (
        "In the recorded run, Hospitals A, B, and C were each reported as "
        "MEDIUM RESOURCE and selected RESOURCE_EFFICIENT_PROFILE."
    ),

    "kem": (
        "ML-KEM (formerly known as Kyber) is a post-quantum key-encapsulation "
        "mechanism used to establish a shared secret. The recorded configuration "
        "is ML-KEM-512. ML-KEM parameter sets include 512, 768, and 1024."
    ),

    "dsa": (
        "ML-DSA (formerly known as Dilithium) is a post-quantum digital-signature "
        "algorithm used to sign and verify data. The recorded configuration is "
        "ML-DSA-44. ML-DSA parameter sets include 44, 65, and 87."
    ),

    "pipeline": (
        "The local simulated transmission pipeline includes ML-KEM key "
        "establishment, ML-DSA signing and verification, HKDF/AES-GCM encryption "
        "and decryption, and an integrity check."
    ),

    "limitation": (
        "Important: this PQC transmission pipeline is a local simulation. It does "
        "not secure Flower's actual network transport."
    ),

    "results": (
        "The recorded Flower run used three clients and three rounds, with no "
        "reported failures. Client logs showed successful local PQC pipeline "
        "checks. These are recorded demo results, not a claim of production-grade "
        "network security."
    ),

    "stack": (
        "The project uses Python, Flower for federated-learning coordination, "
        "PyTorch for the model, psutil for resource profiling, kyber-py for "
        "ML-KEM experimentation, dilithium-py for ML-DSA experimentation, and "
        "HKDF/AES-GCM in the local transmission simulation. The recorded "
        "environment was Windows, Python 3.12, and CPU-based PyTorch."
    ),

    "workflow": [
        "Hospital loads its own local dataset",
        "Client resource profiling classifies available hardware",
        "Decision logic selects a suitable PQC profile",
        "Hospital trains its local model",
        "Local demo pipeline establishes a shared secret and signs/verifies update",
        "Flower server aggregates client updates",
        "Updated global model is returned for the next round",
    ],
}

# ----------------------- Hospital information ----------------
HOSPITALS = {
    "Hospital A": {
        "client": "Client 1",
        "file": "client1_data.csv",
        "classification": "MEDIUM RESOURCE",
        "profile": "RESOURCE_EFFICIENT_PROFILE",
        "kem": "ML-KEM-512",
        "signature": "ML-DSA-44",
        "conversation_records": "200,020",
    },

    "Hospital B": {
        "client": "Client 2",
        "file": "client2_data.csv",
        "classification": "MEDIUM RESOURCE",
        "profile": "RESOURCE_EFFICIENT_PROFILE",
        "kem": "ML-KEM-512",
        "signature": "ML-DSA-44",
        "conversation_records": "60,000",
    },

    "Hospital C": {
        "client": "Client 3",
        "file": "patients_data_with_alerts.xlsx",
        "classification": "MEDIUM RESOURCE",
        "profile": "RESOURCE_EFFICIENT_PROFILE",
        "kem": "ML-KEM-512",
        "signature": "ML-DSA-44",
        "conversation_records": "50,000",
    },
}

# ----------------------- Dataset loading ---------------------
BASE_DIR = Path(__file__).resolve().parent


@st.cache_data(show_spinner=False)
def load_dataset(filename):
    """Read and cache a dataset so it is not reread on every rerun."""
    path = BASE_DIR / filename

    if not path.exists():
        return None, f"File not found beside dashboard.py: {filename}"

    try:
        if path.suffix.lower() == ".csv":
            frame = pd.read_csv(path)

        elif path.suffix.lower() in [".xlsx", ".xls"]:
            frame = pd.read_excel(path)

        else:
            return None, "Unsupported dataset file type."

        return frame, None

    except Exception as exc:
        return None, f"Could not read {filename}: {exc}"


def get_hospital_dataset(hospital_name):
    """Load a hospital dataset only when a page or question needs it."""
    filename = HOSPITALS[hospital_name]["file"]
    frame, _ = load_dataset(filename)
    return frame


# ----------------------- Chat assistant ----------------------
def answer_project_question(question):

    q = question.lower().strip()
    q = " ".join(q.split())

    # ---------- Formal greetings and small talk ----------
    greetings = {
        "hi", "hello", "hey", "hii", "helo",
        "good morning", "good afternoon", "good evening",
        "good day"
    }

    if q in greetings:
        return (
            "Hello! Welcome to the Adaptive PQC-FL Project Assistant. "
            "How may I help you with your project today?"
        )

    if q in {
        "how are you", "how are you?", "how are you doing",
        "how are you doing?", "how r u", "how r u?"
    }:
        return (
            "I am fine, thank you for asking. "
            "How may I assist you with your project?"
        )

    if q in {
        "thank you", "thanks",
        "thank you very much", "thanks a lot"
    }:
        return (
            "You are welcome. Please let me know "
            "if you have any other questions."
        )

    if q in {"bye", "goodbye", "see you", "see you later"}:
        return (
            "Goodbye. Best wishes for your project work and presentation."
        )

    # ---------- Specific ML-KEM parameter questions ----------
    asks_resource = any(k in q for k in [
        "resource", "resources", "hardware", "cpu", "ram",
        "memory", "requirement", "requirements"
    ])

    asks_768 = any(k in q for k in [
        "ml-kem-768", "kyber-768", "kem 768", "kyber 768",
        "768"
    ])

    asks_1024 = any(k in q for k in [
        "ml-kem-1024", "kyber-1024", "kem 1024", "kyber 1024",
        "1024"
    ])

    asks_512 = any(k in q for k in [
        "ml-kem-512", "kyber-512", "kem 512", "kyber 512",
        "512"
    ])

    if asks_768 and asks_resource:
        return (
            "**ML-KEM-768 — Resource suitability**\n\n"
            "ML-KEM-768 is a higher security parameter set than ML-KEM-512. "
            "The exact CPU, RAM, or hardware-class requirement depends on the "
            "thresholds implemented in this project's resource-profiling and "
            "decision code. Those exact thresholds are not currently available "
            "in the dashboard knowledge, so I cannot give a verified hardware "
            "requirement.\n\n"
            "In the current recorded run, all three hospitals were classified "
            "as MEDIUM RESOURCE and selected ML-KEM-512."
        )

    if asks_1024 and asks_resource:
        return (
            "**ML-KEM-1024 — Resource suitability**\n\n"
            "ML-KEM-1024 is the highest security parameter set among "
            "ML-KEM-512, ML-KEM-768, and ML-KEM-1024. It generally has greater "
            "computational and data-size overhead than ML-KEM-512. The exact "
            "CPU, RAM, or hardware-class requirement for this project must be "
            "taken from the implemented profiling thresholds; those values "
            "are not currently available in the dashboard knowledge."
        )

    if asks_512 and asks_resource:
        return (
            "**ML-KEM-512 — Resource suitability**\n\n"
            "ML-KEM-512 is the resource-efficient option in the recorded "
            "project configuration. It was selected for Hospitals A, B, and C, "
            "which were each classified as MEDIUM RESOURCE. The exact CPU and "
            "RAM thresholds should be verified from the project's profiling code."
        )

    # Parameter-set questions without a resource question
    if asks_768:
        return (
            "**ML-KEM-768** is a post-quantum key-encapsulation parameter set. "
            "It provides a higher security level than ML-KEM-512. In this "
            "project, its exact selection criteria depend on the implemented "
            "resource-profiling thresholds."
        )

    if asks_1024:
        return (
            "**ML-KEM-1024** is the highest security parameter set among "
            "ML-KEM-512, ML-KEM-768, and ML-KEM-1024. Its resource-selection "
            "criteria in this project depend on the implemented profiling code."
        )

    if asks_512:
        return (
            "**ML-KEM-512** is the resource-efficient parameter set recorded "
            "for this project. Hospitals A, B, and C were classified as "
            "MEDIUM RESOURCE and selected ML-KEM-512."
        )

    # ---------- Hospital-specific questions ----------
    for hospital_name, info in HOSPITALS.items():

        if hospital_name.lower() in q or info["client"].lower() in q:

            frame = get_hospital_dataset(hospital_name)

            if frame is not None:
                dataset_summary = (
                    f"{len(frame):,} rows and {len(frame.columns)} columns"
                )
                columns = ", ".join(map(str, frame.columns))

            else:
                dataset_summary = "Dataset file is not currently loaded."
                columns = "Unavailable until the dataset is loaded."

            return (
                f"**{hospital_name} ({info['client']})**\n\n"
                f"- Hardware classification: {info['classification']}\n"
                f"- Selected profile: {info['profile']}\n"
                f"- Key encapsulation: {info['kem']}\n"
                f"- Digital signature: {info['signature']}\n"
                f"- Dataset file: {info['file']}\n"
                f"- Dataset details: {dataset_summary}\n"
                f"- Dataset columns: {columns}"
            )

    # ---------- General project questions ----------
    if any(k in q for k in [
        "objective", "aim", "purpose", "goal"
    ]):
        return PROJECT["objective"]

    if any(k in q for k in [
        "problem statement", "problem"
    ]):
        return PROJECT["problem"]

    if any(k in q for k in [
        "existing system", "existing approach"
    ]):
        return PROJECT["existing"]

    if any(k in q for k in [
        "proposed system", "methodology", "proposed method"
    ]):
        return PROJECT["proposed"]

    if any(k in q for k in [
        "federated learning", "what is fl", "raw data"
    ]):
        return PROJECT["fl"]

    if any(k in q for k in [
        "hardware classification", "resource level",
        "adaptive selection", "hardware profile"
    ]):
        return PROJECT["hardware"]

    if any(k in q for k in [
        "ml-kem", "kyber", "key encapsulation"
    ]):
        return PROJECT["kem"]

    if any(k in q for k in [
        "ml-dsa", "dilithium", "digital signature"
    ]):
        return PROJECT["dsa"]

    if any(k in q for k in [
        "pqc pipeline", "transmission pipeline", "hkdf", "aes-gcm"
    ]):
        return PROJECT["pipeline"]

    if any(k in q for k in [
        "limitation", "network security", "actual network"
    ]):
        return PROJECT["limitation"]

    if any(k in q for k in [
        "result", "output", "rounds", "completed", "success"
    ]):
        return PROJECT["results"]

    if any(k in q for k in [
        "technology", "tools", "software", "environment", "libraries"
    ]):
        return PROJECT["stack"]

    if any(k in q for k in [
        "workflow", "steps", "process", "how it works"
    ]):
        return "Project workflow:\n\n" + "\n".join(
            f"{i + 1}. {step}"
            for i, step in enumerate(PROJECT["workflow"])
        )

    if any(k in q for k in [
        "dataset", "columns", "patient data", "records"
    ]):

        pieces = []

        for name in HOSPITALS:

            frame = get_hospital_dataset(name)

            if frame is None:
                pieces.append(f"**{name}:** dataset not loaded.")

            else:
                pieces.append(
                    f"**{name}:** {len(frame):,} rows, "
                    f"{len(frame.columns)} columns. "
                    f"Columns: {', '.join(map(str, frame.columns))}"
                )

        return "\n\n".join(pieces)

    # ---------- Default response ----------
    return (
        "I can help with the Adaptive PQC-FL project. Please ask about "
        "the project objective, methodology, federated learning, hospital "
        "profiles, datasets, ML-KEM, ML-DSA, workflow, implementation, "
        "results, or limitations."
    )


# ----------------------- Hero header -------------------------
st.markdown(
    f"""
    <div class="hero">
      <h1>🔐 Adaptive PQC-FL Command Centre</h1>
      <p>{PROJECT['title']}</p>
      <p>Healthcare • Federated Learning • Resource-aware Post-Quantum Cryptography</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# ----------------------- Sidebar -----------------------------
with st.sidebar:

    st.title("Navigation")

    page = st.radio(
        "Explore",
        [
            "Overview",
            "Combined FL Results",
            "Hospital Profiles",
            "Patient Data Explorer",
            "Federated Journey",
            "PQC Learning Lab",
            "Project Assistant",
        ],
        label_visibility="collapsed",
    )

    st.divider()
    st.caption(
        "Frontend only — does not start or modify the Flower backend."
    )


# ----------------------- Overview ----------------------------
if page == "Overview":

    m1, m2, m3, m4 = st.columns([1, 1, 1, 1], gap="medium")

    m1.metric("Hospitals", "3")
    m2.metric("Recorded rounds", "3")
    m3.metric("Hardware class", "Medium")
    m4.metric("PQC profile", "Resource-efficient")

    st.subheader("Project at a glance")
    st.write(PROJECT["objective"])

    left, right = st.columns(2)

    with left:

        st.markdown("#### The challenge")
        st.write(PROJECT["problem"])

        st.markdown("#### The proposed approach")
        st.write(PROJECT["proposed"])

    with right:

        st.markdown("#### Federated learning")
        st.write(PROJECT["fl"])

        st.markdown("#### Recorded demo result")
        st.write(PROJECT["results"])

    st.info(PROJECT["limitation"])


# ----------------------- Combined FL Results -----------------
elif page == "Combined FL Results":

    st.header("Combined Federated Learning Results")

    st.write(
        "This page presents the combined federated learning "
        "overview of Hospital A, Hospital B, and Hospital C."
    )

    # Calculate total records from the three local datasets
    total_records = sum(
        int(info["conversation_records"].replace(",", ""))
        for info in HOSPITALS.values()
    )

    # Combined project metrics
    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Participating Hospitals", "3")
    col2.metric(
        "Total Local Dataset Records",
        f"{total_records:,}"
    )
    col3.metric("Federated Learning Rounds", "3")
    col4.metric("Reported Round Failures", "0")

    st.divider()

    st.subheader("Combined Hospital Participation")

    combined_data = []

    for name, info in HOSPITALS.items():

        combined_data.append({
            "Hospital": name,
            "Client": info["client"],
            "Local Dataset Records": info["conversation_records"],
            "Hardware Classification": info["classification"],
            "Selected PQC Profile": info["profile"],
            "Key Encapsulation": info["kem"],
            "Digital Signature": info["signature"],
        })

    combined_df = pd.DataFrame(combined_data)

    st.dataframe(
        combined_df,
        use_container_width=True,
        hide_index=True
    )

    st.divider()

    st.subheader("Global Federated Learning Model")

    st.success(
        "The recorded Flower execution completed with "
        "three participating clients, three training rounds, "
        "and no reported failures."
    )

    st.markdown("### How the combined model is obtained")

    st.markdown("""
    1. Hospital A trains its local model using its own dataset.
    2. Hospital B trains its local model using its own dataset.
    3. Hospital C trains its local model using its own dataset.
    4. The Flower server aggregates the participating clients' model updates.
    5. The aggregated global model is distributed back to the clients.
    """)

    st.info(
        "The global model combines learning from all three hospitals. "
        "The hospital datasets remain separate; their raw patient records "
        "are not merged into one central dataset."
    )

    st.divider()

    st.subheader("Combined PQC Configuration")

    pqc_col1, pqc_col2, pqc_col3 = st.columns(3)

    pqc_col1.metric("Hospital A", "ML-KEM-512")
    pqc_col2.metric("Hospital B", "ML-KEM-512")
    pqc_col3.metric("Hospital C", "ML-KEM-512")

    st.write("**Digital Signature:** ML-DSA-44")
    st.write("**Selected Profile:** RESOURCE_EFFICIENT_PROFILE")

    st.warning(
        "The recorded PQC transmission pipeline is a local simulation. "
        "It does not secure Flower's actual network transport."
    )

    st.caption(
        "Note: Total dataset records represent the sum of the three "
        "local datasets, not a centrally merged dataset. "
        "No global accuracy value is displayed because it is not "
        "available in the recorded dashboard results."
    )


# ----------------------- Hospital profiles -------------------
elif page == "Hospital Profiles":

    st.header("Hospital Resource Classification")

    st.caption(
        "Each hospital is shown separately using the recorded classification."
    )

    cols = st.columns(3)

    for col, (name, info) in zip(cols, HOSPITALS.items()):

        with col:

            st.markdown(f"### {name}")
            st.caption(info["client"])
            st.success(info["classification"])

            st.markdown("**Selected profile**")
            st.code(info["profile"])

            st.markdown("**Cryptographic configuration**")
            st.write(f"Key encapsulation: `{info['kem']}`")
            st.write(f"Digital signature: `{info['signature']}`")

            frame = get_hospital_dataset(name)

            if frame is not None:

                st.metric(
                    "Loaded dataset rows",
                    f"{len(frame):,}"
                )

                st.metric(
                    "Dataset columns",
                    len(frame.columns)
                )

            else:

                st.warning(
                    f"Place `{info['file']}` beside dashboard.py "
                    "to load its dataset."
                )

    st.subheader("Comparison")

    comparison = pd.DataFrame([
        {
            "Hospital": name,
            "Client": info["client"],
            "Hardware classification": info["classification"],
            "Selected profile": info["profile"],
            "KEM": info["kem"],
            "Signature": info["signature"],
        }
        for name, info in HOSPITALS.items()
    ])

    st.dataframe(
        comparison,
        use_container_width=True,
        hide_index=True
    )


# ----------------------- Patient data explorer ---------------
elif page == "Patient Data Explorer":

    st.header("Patient Dataset Explorer")

    st.caption(
        "Displays records from the dataset files placed beside dashboard.py. "
        "Use only synthetic or properly anonymized data for demonstrations."
    )

    selected_hospital = st.selectbox(
        "Choose hospital dataset",
        list(HOSPITALS.keys())
    )

    frame = get_hospital_dataset(selected_hospital)

    if frame is None:

        st.error(
            f"Could not load `{HOSPITALS[selected_hospital]['file']}`. "
            "Copy the dataset into the same folder as dashboard.py."
        )

    else:

        st.metric("Rows", f"{len(frame):,}")
        st.metric("Columns", len(frame.columns))

        search = st.text_input(
            "Search records (searches across displayed values)"
        )

        filtered = frame

        if search.strip():

            mask = frame.astype(str).apply(
                lambda col: col.str.contains(
                    search,
                    case=False,
                    na=False
                )
            ).any(axis=1)

            filtered = frame[mask]

        st.caption(
            f"Showing {len(filtered):,} matching records"
        )

        st.dataframe(
            filtered,
            use_container_width=True,
            hide_index=True
        )

        with st.expander("Column guide"):

            st.write("Columns present in this file:")

            for column in frame.columns:
                st.write(f"- `{column}`")

        csv_bytes = filtered.to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            "Download filtered rows as CSV",
            data=csv_bytes,
            file_name=(
                f"{selected_hospital.lower().replace(' ', '_')}_filtered.csv"
            ),
            mime="text/csv",
        )


# ----------------------- Federated journey -------------------
elif page == "Federated Journey":

    st.header("Federated Learning Journey")

    st.caption(
        "Explore the conceptual sequence used in the project."
    )

    step = st.slider(
        "Move through the workflow",
        1,
        len(PROJECT["workflow"]),
        1
    )

    st.progress(step / len(PROJECT["workflow"]))

    for i, description in enumerate(PROJECT["workflow"], start=1):

        if i < step:

            st.markdown(
                f"✅ **Step {i}:** {description}"
            )

        elif i == step:

            st.info(
                f"**Step {i}:** {description}"
            )

        else:

            st.markdown(
                f"○ Step {i}: {description}"
            )

    st.markdown("#### What stays local?")

    st.write(
        "Hospital datasets are used for local training. The federated-learning "
        "concept is to share model updates rather than centralize raw patient data."
    )


# ----------------------- PQC Learning Lab --------------------
elif page == "PQC Learning Lab":

    st.header("Post-Quantum Cryptography Learning Lab")

    choice = st.selectbox(
        "Choose a component",
        ["ML-KEM", "ML-DSA", "Combined demo pipeline"]
    )

    if choice == "ML-KEM":

        st.subheader("ML-KEM — Key Encapsulation")
        st.write(PROJECT["kem"])

        st.markdown(
            "**Role in this project:** establish a shared secret used "
            "by the local simulated transmission pipeline."
        )

        st.markdown(
            "**Parameter sets:** ML-KEM-512, ML-KEM-768, ML-KEM-1024."
        )

    elif choice == "ML-DSA":

        st.subheader("ML-DSA — Digital Signatures")
        st.write(PROJECT["dsa"])

        st.markdown(
            "**Role in this project:** sign and verify model-update data "
            "in the local simulated pipeline."
        )

        st.markdown(
            "**Parameter sets:** ML-DSA-44, ML-DSA-65, ML-DSA-87."
        )

    else:

        st.subheader("Combined local demo pipeline")
        st.write(PROJECT["pipeline"])
        st.warning(PROJECT["limitation"])

    st.divider()

    st.markdown("#### Project workflow")

    st.write("\n".join(
        f"{i+1}. {x}"
        for i, x in enumerate(PROJECT["workflow"])
    ))


# ----------------------- Project assistant ------------------
elif page == "Project Assistant":

    st.header("🤖 Project Assistant")

    st.write(
        "Ask about the project objective, methodology, hospitals, datasets, "
        "federated learning, ML-KEM, ML-DSA, workflow, implementation, results, "
        "or limitations. Greetings and small talk are supported too."
    )

    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    for message in st.session_state.chat_history:

        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    prompt = st.chat_input(
        "Ask a detailed project question..."
    )

    if prompt:

        st.session_state.chat_history.append({
            "role": "user",
            "content": prompt
        })

        response = answer_project_question(prompt)

        st.session_state.chat_history.append({
            "role": "assistant",
            "content": response
        })

        st.rerun()

    if st.button("Clear conversation"):

        st.session_state.chat_history = []
        st.rerun()


# ----------------------- Footer ------------------------------
st.divider()

st.caption(
    "Project demo dashboard. Dataset views display the files available "
    "beside this script. Verify all results and anonymize patient data "
    "before presenting."
)
