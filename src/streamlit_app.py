"""This module dedicates to build a userfriendly streamlit app
to interact with AI personal workspace manager
"""

# ------------------------------------------ #
#                 IMPORTS                    #
# ------------------------------------------ #
import logging
import ollama
import os
import streamlit as st
import sys
import time

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.database_reader import JsonDatabaseManager

logging.basicConfig(level=logging.INFO)


def create_answer_prompt(context, question):
    """
        context: list of dicts from the JSON file
        question: user question string
        """

    if not context:
        context_text = "NO DATA AVAILABLE"
    else:
        context_text = "\n".join(
            f"""
    Task ID: {c['id']}
    Project: {c['project']}
    Task Description: {c['task_desc']}
    Start Date: {c['start_date']}
    End Date: {c['end_date']}
    """.strip()
            for c in context
        )

    return f"""
    You are a strict question-answering system.

    RULES (MANDATORY):
    - Use ONLY the information in the TASK DATA section.
    - You MAY filter tasks by field values and extract fields.
    - Field matching is CASE-INSENSITIVE.
    - If EXACTLY ONE task matches the filter, you MUST answer using that task.
    - Do NOT invent or assume data.
    - Dates must be returned exactly as written.
    - Ignore records with values "None" or "nan" unless explicitly asked.

    TASK DATA:
    {context_text}

    QUESTION:
    {question}

    ANSWER:
    """


# ------------------------------------------ #
#            STREAMLIT APP CLASS             #
# ------------------------------------------ #
class WorkSpcApp(object):

    def __init__(self):
        logging.info("WorkSpace Management App started ...")
        self.__app_name = "WORKSPCMGT"
        self.model = "llama2"
        self.tab1, self.tab2 = st.tabs([
            "Chat",
            "Tracker"
        ])
        self.json_database = JsonDatabaseManager()
        if "messages" not in st.session_state:
            st.session_state.messages = []

        if "json_data" not in st.session_state:
            st.session_state.json_data = self.json_database.read_json_data()

        # sidebar creation
        self.create_sidebar()

        # setup chat tab
        with self.tab1:
            self.create_chat_tab()

        # setup tracker tab
        with self.tab2:
            self.create_tracker_tab()

    def create_sidebar(self):
        """sidebar has model selection ui elements
        :return: None
        """
        with st.sidebar:
            self.model = st.selectbox(
                "choose a model",
                ["llama2", "llama3", "mistral"]
            )
            logging.info(f"Model selected: {self.model}")

    def create_chat_tab(self):
        """Creates chat tab
        :return:
        """
        st.header("Chat with your personal AI tracker Agent")

        # load data from json file to answer questions
        json_data = self.json_database.read_json_as_txt()

        # prompt for user input and save to chat history
        if prompt := st.chat_input("Your Question: "):
            updated_prompt = create_answer_prompt(json_data, prompt)
            print(updated_prompt)

            st.session_state.messages.append({"role": "user", "content": updated_prompt, "question": prompt})
            logging.info(f"User input: {prompt}")

            # display user query
            for message in st.session_state.messages:
                with st.chat_message(message["role"]):
                    st.write(message["question"])

            # generate a response from AI assistant
            if st.session_state.messages[-1]["role"] != "assistant":
                with st.chat_message("assistant"):
                    logging.info("Generating response ...")
                    start_time = time.time()

                    with st.spinner("Writing ..."):
                        try:
                            response = ollama.chat(
                                model=self.model,
                                messages=st.session_state.messages
                            )
                            duration = time.time() - start_time
                            assistant_message = response['message']['content']
                            assistant_message_with_duration = f"{assistant_message}\n\nDuration: {duration: .2f} seconds"
                            logging.info(assistant_message_with_duration)
                            st.session_state.messages.append({'role': 'assistant', 'content': assistant_message_with_duration, "question": assistant_message_with_duration})
                            st.write(assistant_message_with_duration)

                        except Exception as e:
                            logging.error(f"response generation failed due to {str(e)}")

    def create_tracker_tab(self):
        """Creates tracker tab
        :return:
        """
        st.header("Workload tracker ...")
        edited_df = st.data_editor(
            st.session_state.json_data,
            num_rows="dynamic",
            use_container_width=True,
        )

        if st.button("💾 Save", key="save_json"):
            edited_df.astype(str).to_json(
                self.json_database.json_file,
                orient="records",
                indent=2
            )
            st.success("Database saved successfully!")


if __name__ == "__main__":
    print("TEST1: OPEN STREAMLIT APP")
    myapp = WorkSpcApp()
