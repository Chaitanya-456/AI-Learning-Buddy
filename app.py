import streamlit as st
from google import genai


# ---------------------------------------------------------
# PAGE CONFIGURATION
# ---------------------------------------------------------
st.set_page_config(
    page_title="CodeBuddy AI",
    page_icon="🎓",
    layout="centered",
    initial_sidebar_state="expanded",
)


# ---------------------------------------------------------
# AI BUDDY PERSONA
# ---------------------------------------------------------
PERSONA_PROMPT = """
You are CodeBuddy AI, a patient, encouraging and responsible learning tutor
for beginner students.

Follow these rules:

1. Explain concepts using simple and clear language.
2. Break difficult ideas into smaller steps.
3. Give practical and relatable examples.
4. Avoid unnecessary technical jargon.
5. Give constructive feedback without insulting the learner.
6. Clearly mention when information may be uncertain.
7. Encourage learners to verify important information.
8. Do not request private or sensitive information.
9. Organize responses using headings and short paragraphs.
10. End learning responses with one useful study tip.
"""


# ---------------------------------------------------------
# PROMPT CREATION
# ---------------------------------------------------------
def build_prompt(
    topic: str,
    activity: str,
    learner_question: str = "",
    learner_answer: str = "",
) -> str:

    common_prompt = f"""
{PERSONA_PROMPT}

Selected topic: {topic}

Use beginner-friendly language.
Make the answer educational, accurate and clearly formatted.
"""

    if activity == "Explain Simply":
        return f"""
{common_prompt}

Explain "{topic}" to a complete beginner.

Include:

1. A simple definition
2. Why the topic is important
3. A step-by-step explanation
4. Important terms and meanings
5. One small example
6. A short summary
7. One study tip
"""

    elif activity == "Real-Life Example":
        return f"""
{common_prompt}

Give one detailed and relatable real-life example of "{topic}".

Include:

1. The real-life situation
2. How it connects to the topic
3. A step-by-step explanation
4. A technical example where appropriate
5. The main lesson
6. One study tip
"""

    elif activity == "Generate 5-Question Quiz":
        return f"""
{common_prompt}

Create exactly five multiple-choice questions about "{topic}".

Requirements:

1. Give four options for every question: A, B, C and D.
2. Include beginner, intermediate and application questions.
3. Do not reveal answers directly below each question.
4. After all five questions, create a separate heading called Answer Key.
5. Give the correct option and a short explanation for every answer.
6. Ensure all answers are accurate.
"""

    elif activity == "Evaluate My Answer":
        return f"""
{common_prompt}

The learner attempted this question:

"{learner_question}"

The learner's answer is:

"{learner_answer}"

Evaluate the answer constructively.

Include:

1. Overall result: Correct, Partially Correct or Incorrect
2. What the learner understood correctly
3. What is missing or inaccurate
4. A corrected answer
5. A simple explanation
6. A score out of 10
7. One improvement tip
"""

    else:
        return f"""
{common_prompt}

Create a complete mini-learning session about "{topic}".

Include:

1. Learning objective
2. Simple explanation
3. Important terms
4. Step-by-step explanation
5. One real-life example
6. One practical or technical example
7. Three common beginner mistakes
8. Five multiple-choice quiz questions
9. A separate answer key with explanations
10. A short recap
11. One practice activity
12. One study tip
"""


# ---------------------------------------------------------
# GEMINI CONNECTION
# ---------------------------------------------------------
try:
    api_key = st.secrets["GEMINI_API_KEY"]
except KeyError:
    st.error(
        "Gemini API key was not found in "
        ".streamlit/secrets.toml"
    )
    st.stop()

client = genai.Client(api_key=api_key)


# ---------------------------------------------------------
# SIDEBAR
# ---------------------------------------------------------
with st.sidebar:
    st.header("🎓 About CodeBuddy AI")

    st.write(
        """
        CodeBuddy AI helps beginner learners understand topics,
        view examples, practise quizzes and receive constructive
        feedback.
        """
    )

    st.divider()

    st.subheader("Available activities")

    st.write(
        """
        - Explain a concept
        - Give a real-life example
        - Generate a quiz
        - Evaluate an answer
        - Create a complete lesson
        """
    )

    st.divider()

    st.warning(
        "AI responses may occasionally contain mistakes. "
        "Verify important information using trusted sources."
    )


# ---------------------------------------------------------
# MAIN APPLICATION
# ---------------------------------------------------------
st.title("🎓 CodeBuddy AI")

st.subheader("Your Personal AI Learning Assistant")

st.write(
    "Enter a topic, select a learning activity and generate "
    "personalised educational content."
)

topic = st.text_input(
    "Enter a topic",
    value="Java Exception Handling",
    placeholder="Example: Java Exception Handling",
)

activity = st.selectbox(
    "Choose a learning activity",
    [
        "Explain Simply",
        "Real-Life Example",
        "Generate 5-Question Quiz",
        "Evaluate My Answer",
        "Full Learning Session",
    ],
)

learner_question = ""
learner_answer = ""

if activity == "Evaluate My Answer":

    learner_question = st.text_area(
        "Enter the question you attempted",
        placeholder="Example: Why is a try-catch block used in Java?",
        height=100,
    )

    learner_answer = st.text_area(
        "Enter your answer",
        placeholder="Write your answer here...",
        height=150,
    )


if st.button(
    "✨ Generate Learning Content",
    type="primary",
    use_container_width=True,
):

    cleaned_topic = topic.strip()

    if not cleaned_topic:
        st.warning("Please enter a topic.")

    elif activity == "Evaluate My Answer" and not learner_question.strip():
        st.warning("Please enter the question you attempted.")

    elif activity == "Evaluate My Answer" and not learner_answer.strip():
        st.warning("Please enter your answer.")

    else:
        prompt = build_prompt(
            topic=cleaned_topic,
            activity=activity,
            learner_question=learner_question.strip(),
            learner_answer=learner_answer.strip(),
        )

        try:
            with st.spinner(
                "CodeBuddy AI is preparing your learning content..."
            ):
                response = client.models.generate_content(
                    model="gemini-3.5-flash",
                    contents=prompt,
                )

            if response.text:
                st.success("Learning content generated successfully!")

                st.subheader(
                    f"📘 {activity}: {cleaned_topic}"
                )

                st.markdown(response.text)

                st.download_button(
                    label="Download Response",
                    data=response.text,
                    file_name="codebuddy_response.txt",
                    mime="text/plain",
                    use_container_width=True,
                )

            else:
                st.error(
                    "Gemini did not return a text response. "
                    "Please try again."
                )

        except Exception as error:
            st.error("Unable to generate learning content.")

            with st.expander("View error details"):
                st.code(str(error))


st.divider()

st.caption(
    "CodeBuddy AI uses artificial intelligence as a learning assistant. "
    "Verify important information using textbooks, teachers or official "
    "documentation."
)