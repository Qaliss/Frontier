# Page configuration must be the first Streamlit call.
import os
from datetime import datetime

import arxiv
import streamlit as st
from groq import Groq

st.set_page_config(
    page_title="Frontier",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded",
)

API_SOFT_LIMIT = 20
MODEL = "llama-3.3-70b-versatile"
DAILY_TOPICS = {
    "Robotics": "robotics",
    "BCI/Neurotech": "brain-computer interface OR neurotechnology",
    "Energy": "energy technology OR renewable energy",
    "Space": "space exploration OR astrophysics",
    "Surgical Tech": "surgical technology OR robotic surgery",
    "Wearables": "wearable technology OR wearable sensors",
}

# Initialize session state
if "paper_summaries" not in st.session_state:
    st.session_state.paper_summaries = {}
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "today_frontier_papers" not in st.session_state:
    st.session_state.today_frontier_papers = []


def get_api_key():
    try:
        return st.secrets["GROQ_API_KEY"] or os.environ.get("GROQ_API_KEY")
    except (KeyError, FileNotFoundError):
        return os.environ.get("GROQ_API_KEY")


def record_api_call():
    st.session_state.api_calls = st.session_state.get("api_calls", 0) + 1
    if st.session_state.api_calls == API_SOFT_LIMIT + 1:
        st.info(
            "You’ve made 20 AI requests this session. You can keep going; "
            "this is a friendly usage reminder."
        )


def paper_prompt(paper, expertise):
    authors = ", ".join(str(author) for author in paper.authors)
    return f"""
Title: {paper.title}
Abstract: {paper.summary}
Authors: {authors}
Published: {paper.published}
User expertise: {expertise}

You are a research curator helping people understand cutting-edge developments.
Write a clear, student-level summary adjusted for a {expertise.lower()} reader.
Explain technical terms and use a familiar analogy when helpful. Include:
- What this study tackled
- How the researchers approached it
- Key discoveries and what the results mean
- Why it matters in the real world

Then add a "Talking Points" section with these four labeled items:
- Hook line: one engaging opening sentence
- What happened: a plain-language description of the result
- Why it matters: the practical significance
- Question to pose to viewers: one open-ended question
Keep each item concise and use only facts supported by the abstract.
"""


def generate_paper_content(paper, expertise, include_talking_points=False):
    paper_id = paper.entry_id
    cached = st.session_state.paper_summaries.get(paper_id)
    if cached and cached.get("expertise") == expertise and (
        not include_talking_points or cached.get("talking_points")
    ):
        return cached
    if ai_client is None:
        return None

    record_api_call()
    response = ai_client.chat.completions.create(
        messages=[{"role": "user", "content": paper_prompt(paper, expertise)}],
        model=MODEL,
    )
    content = response.choices[0].message.content or ""
    summary, separator, talking_points = content.partition("Talking Points")
    result = {
        "title": paper.title,
        "summary": summary.strip(),
        "talking_points": (
            f"Talking Points{talking_points}".strip() if separator else ""
        ),
        "expertise": expertise,
        "url": paper.pdf_url,
        "category": paper.primary_category,
    }
    st.session_state.paper_summaries[paper_id] = result
    return result


ai_api_key = get_api_key()
ai_client = Groq(api_key=ai_api_key) if ai_api_key else None
paper_client = arxiv.Client()

if ai_client is None:
    st.warning(
        "AI features need a Groq API key. Add `GROQ_API_KEY` to "
        "`.streamlit/secrets.toml` or your environment."
    )

# Header section
col1, col2, col3 = st.columns([2, 1, 1])
with col1:
    st.title("🔬 Frontier")
    st.caption("Discover and understand the latest research with AI-powered summaries")

with col2:
    st.markdown("**Built by:** Pranau Narasimhan")
    st.markdown("**Connect:** https://www.linkedin.com/in/pranau-narasimhan-19614521a/")

with col3:
    if st.button("💌 Give Feedback"):
        st.info("Send feedback to: pranaunaras12@gmail.com")

with st.expander("🎯 How to Use This Tool", expanded=True):
    st.markdown("""
    **Perfect for:** Students, researchers, academics, or anyone curious about cutting-edge science

    **How it works:**
    1. **Search** - Enter a research topic. (Broader fields work best. More specific fields and searches may come in the future)
    2. **Browse** - View AI-generated summaries of the latest papers
    3. **Chat** - Ask questions about the papers you've viewed. (Number of messages with assistant is currently limited)

    **Try these example searches:**
    - "Quantum"
    - "AI"
    - "Biology"
    """)

# Today's Frontier
st.subheader("🌅 Today’s Frontier")
st.caption("Explore three recent arXiv papers from each topic you select.")
selected_topics = st.multiselect(
    "Choose topics for today",
    list(DAILY_TOPICS),
    default=["Robotics"],
    key="daily_frontier_topics",
)
if st.button("Explore Today’s Frontier", type="primary"):
    st.session_state.today_frontier_papers = []
    with st.spinner("Finding recent papers..."):
        try:
            for topic in selected_topics:
                search = arxiv.Search(
                    query=DAILY_TOPICS[topic],
                    max_results=3,
                    sort_by=arxiv.SortCriterion.SubmittedDate,
                )
                papers = list(paper_client.results(search))
                st.session_state.today_frontier_papers.extend(
                    (topic, paper) for paper in papers
                )
            if not selected_topics:
                st.info("Select at least one topic to explore.")
            elif not st.session_state.today_frontier_papers:
                st.warning("No recent papers were found for those topics.")
        except Exception as e:
            st.error(f"Couldn’t fetch Today’s Frontier papers: {e}")

for topic, paper in st.session_state.today_frontier_papers:
    with st.expander(f"📄 {topic}: {paper.title}", expanded=False):
        st.write(f"**Published:** {paper.published.strftime('%Y-%m-%d')}")
        st.write(f"**Authors:** {', '.join(str(author) for author in paper.authors)}")
        st.write(f"**PDF:** [View Paper]({paper.pdf_url})")
        try:
            content = generate_paper_content(
                paper, "Beginner", include_talking_points=True
            )
            if content:
                st.markdown("### 🤖 Student-Level Summary")
                st.write(content["summary"])
                st.markdown("### 🎙️ Talking Points")
                st.write(content["talking_points"])
            else:
                st.info("Add a Groq API key to generate the summary and talking points.")
        except Exception as e:
            st.error(f"Couldn’t generate this paper’s summary: {e}")

# User inputs
option = st.text_input("Choose your interest!", placeholder="e.g., Biology, Quantum, AI, Computer Science")

expertise = st.selectbox(
    "Choose your experience level",
    ('Beginner', 'Intermediate', 'Advanced')
)

# Sidebar
with st.sidebar:
    st.header("💬 Research Assistant")

    # Display chat history
    if st.session_state.chat_history:
        st.markdown('<div class="chat-container">', unsafe_allow_html=True)

        for message in st.session_state.chat_history:
            if message['role'] == 'user':
                st.markdown(f'''
                <div class="user-message">
                    <div>{message['content']}</div>
                    <div class="timestamp">{message['timestamp']}</div>
                </div>
                ''', unsafe_allow_html=True)
            else:
                st.markdown(f'''
                <div class="assistant-message">
                    <div>{message['content']}</div>
                    <div class="timestamp">{message['timestamp']}</div>
                </div>
                ''', unsafe_allow_html=True)

        st.markdown('</div>', unsafe_allow_html=True)
    else:
        st.info("💭 Start a conversation by asking about the papers you've viewed!")

    # Input form for chat
    with st.form(key='chat_form', clear_on_submit=True):
        user_question = st.text_area(
            "Ask about any paper you've viewed:",
            placeholder="What would you like to know about the papers?",
            height=80,
            key="user_input"
        )

        col1, col2 = st.columns([2, 1])
        with col1:
            submit_button = st.form_submit_button("Send 📤", use_container_width=True)
        with col2:
            clear_button = st.form_submit_button("Clear 🗑️", use_container_width=True)

    # Handle clear button
    if clear_button:
        st.session_state.chat_history = []
        st.rerun()

    # Handle message submission
    if submit_button and user_question.strip():
        # Check if there are papers to reference
        if not st.session_state.paper_summaries:
            error_message = "⚠️ No papers loaded yet. Please search for and view some papers first before asking questions."
            st.session_state.chat_history.append({
                'role': 'assistant',
                'content': error_message,
                'timestamp': datetime.now().strftime("%H:%M")
            })
            st.rerun()

        # Add user message to history
        st.session_state.chat_history.append({
            'role': 'user',
            'content': user_question,
            'timestamp': datetime.now().strftime("%H:%M")
        })

        # Prepare context from papers
        context = ""
        paper_count = 0
        for data in st.session_state.paper_summaries.values():
            context += f"\nPaper: {data['title']}\nSummary: {data['summary']}\n---"
            paper_count += 1

        if ai_client is None:
            st.session_state.chat_history.append({
                'role': 'assistant',
                'content': "⚠️ Chat is unavailable until a Groq API key is configured.",
                'timestamp': datetime.now().strftime("%H:%M")
            })
            st.rerun()

        record_api_call()

        try:
            # Show typing indicator in main area temporarily
            with st.spinner('🤔 Research Assistant is thinking...'):
                # Build conversation messages for API (including chat history)
                conversation_messages = []

                # Add system context with papers
                conversation_messages.append({
                    "role": "system",
                    "content": f"""You are a research assistant helping a {expertise.lower()}-level user understand academic papers.

                            Available Papers ({paper_count} papers):
                            {context}

                            Guidelines:
                            - Reference specific papers by title when relevant
                            - Maintain conversation context from previous messages
                            - Use analogies for complex concepts at {expertise.lower()} level
                            - Keep responses concise but informative (max 250 words)
                            - If comparing papers, highlight key differences or connections
                            - Remember what was discussed previously in this conversation"""
                })

                # Add recent chat history (last 10 messages to maintain context while staying within token limits)
                recent_history = st.session_state.chat_history[-11:-1] if len(st.session_state.chat_history) > 1 else []

                for msg in recent_history:
                    if msg['role'] == 'user':
                        conversation_messages.append({
                            "role": "user",
                            "content": msg['content']
                        })
                    elif msg['role'] == 'assistant' and not msg['content'].startswith('⚠️') and not msg['content'].startswith('❌'):
                        conversation_messages.append({
                            "role": "assistant",
                            "content": msg['content']
                        })

                # Add current user question
                conversation_messages.append({
                    "role": "user",
                    "content": user_question
                })

                # Make API call with full conversation context
                deeper = ai_client.chat.completions.create(
                    messages=conversation_messages,
                    model=MODEL,
                    temperature=0.7,
                    max_tokens=400
                )

                # Add assistant response to history
                assistant_response = deeper.choices[0].message.content
                st.session_state.chat_history.append({
                    'role': 'assistant',
                    'content': assistant_response,
                    'timestamp': datetime.now().strftime("%H:%M")
                })

        except Exception as e:
            error_message = f"❌ Sorry, there was an error: {str(e)}"
            st.session_state.chat_history.append({
                'role': 'assistant',
                'content': error_message,
                'timestamp': datetime.now().strftime("%H:%M")
            })

        # Rerun to update the interface
        st.rerun()

    # Show stats
    if st.session_state.paper_summaries:
        st.markdown(f'<div class="chat-stats">📚 {len(st.session_state.paper_summaries)} papers loaded</div>', unsafe_allow_html=True)
        if st.session_state.chat_history:
            message_count = len([msg for msg in st.session_state.chat_history if msg['role'] == 'user'])
            st.markdown(f'<div class="chat-stats">💬 {message_count} questions asked</div>', unsafe_allow_html=True)
    else:
        st.warning("📄 Search for papers above to start chatting!")

# Main content area - Paper discovery
if option:
    st.subheader(f"🔍 Latest papers on: **{option}**")

    with st.container():
        search = arxiv.Search(
            query=option,
            max_results=10,
            sort_by=arxiv.SortCriterion.SubmittedDate
        )

        # Add a progress bar for loading papers
        progress_bar = st.progress(0)
        paper_count = 0

        try:
            papers_list = list(paper_client.results(search))
            total_papers = len(papers_list)

            if total_papers == 0:
                st.warning("No papers found for this search term. Try a different keyword!")
            else:
                for i, r in enumerate(papers_list):
                    paper_id = r.entry_id

                    # Update progress
                    progress_bar.progress((i + 1) / total_papers)

                    with st.expander(f"📄 {r.title}", expanded=False):
                        col1, col2 = st.columns([3, 1])

                        with col1:
                            st.title(r.title)
                            st.write(f"**Published:** {r.published.strftime('%Y-%m-%d')}")
                            st.write(f"**Authors:** {', '.join([str(author) for author in r.authors])}")

                        with col2:
                            st.metric("Category", r.primary_category)
                            st.write(f"**PDF:** [View Paper]({r.pdf_url})")

                        # Generate or retrieve summary
                        cached = st.session_state.paper_summaries.get(paper_id)
                        if not cached or cached.get("expertise") != expertise:
                            with st.status("Generating AI summary...", expanded=False) as status:
                                try:
                                    content = generate_paper_content(r, expertise)
                                    if content:
                                        status.update(label="Summary generated!", state="complete")
                                    else:
                                        status.update(label="AI summary unavailable", state="error")

                                except Exception as e:
                                    st.error(f"Error generating summary: {str(e)}")
                                    continue

                        # Display the summary
                        if paper_id in st.session_state.paper_summaries:
                            st.markdown("### 🤖 AI Summary")
                            st.write(st.session_state.paper_summaries[paper_id]['summary'])

                # Remove progress bar when done
                progress_bar.empty()

        except Exception as e:
            st.error(f"Error fetching papers: {str(e)}")
            progress_bar.empty()

else:
    st.info("👆 Enter a research topic above to discover the latest papers!")

# Optional: Add a function to manage chat history size
def maintain_chat_history_size(max_messages=30):
    """Keep only the last max_messages in chat history"""
    if len(st.session_state.chat_history) > max_messages:
        st.session_state.chat_history = st.session_state.chat_history[-max_messages:]

# Clean up chat history if it gets too long
maintain_chat_history_size()
