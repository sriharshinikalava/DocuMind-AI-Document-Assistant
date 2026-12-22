
import streamlit as st
import requests

API_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="AI Document Assistant",
    page_icon="📚",
    layout="wide"
)

st.title("📚 AI Document Assistant")
st.caption("Upload your PDF and ask questions using AI.")

st.sidebar.header("Upload Documents")

uploaded_file = st.sidebar.file_uploader(
    "Choose a PDF file",
    type=["pdf"]
)

if uploaded_file is not None:

    if st.sidebar.button("Upload Document"):

        with st.spinner("Reading and processing PDF..."):

            try:
                response = requests.post(
                    f"{API_URL}/documents/upload",
                    files={
                        "file": (
                            uploaded_file.name,
                            uploaded_file.getvalue(),
                            "application/pdf"
                        )
                    },
                    timeout=300
                )

                response.raise_for_status()

                result = response.json()

                st.sidebar.success(result["message"])

                st.sidebar.write(
                    f"Pages processed: {result['pages_processed']}"
                )

                st.sidebar.write(
                    f"Chunks created: {result['chunks_created']}"
                )

            except requests.RequestException as error:
                st.sidebar.error(f"Upload failed: {error}")


st.divider()

st.subheader("Ask Your Document")

question = st.text_input(
    "Enter your question",
    placeholder="What does this document explain?"
)

if st.button("Get Answer", type="primary"):

    if not question.strip():
        st.warning("Please enter a question.")

    else:

        with st.spinner("Searching your documents..."):

            try:
                response = requests.post(
                    f"{API_URL}/ask",
                    json={"question": question},
                    timeout=120
                )

                response.raise_for_status()

                result = response.json()

                st.subheader("AI Answer")
                st.write(result["answer"])

                st.subheader("Source References")

                for source in result["sources"]:

                    with st.expander(
                        f"{source['filename']} - Page {source['page']}"
                    ):
                        st.write(source["text"])
                        st.caption(
                            f"Retrieval distance: {source['distance']:.4f}"
                        )

            except requests.RequestException as error:
                st.error(f"Could not get an answer: {error}")
