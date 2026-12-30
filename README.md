# Frontier

Frontier is a Streamlit research assistant that helps students explore recent
arXiv papers. Search a topic or use **Today’s Frontier** to browse the three
most recently submitted papers for each selected topic. Frontier generates
plain-language summaries, talking points for sharing research, and supports
follow-up questions in a paper-aware chat.

Summaries are tailored to Beginner, Intermediate, or Advanced readers. Generated
paper content is cached in the current Streamlit session by arXiv paper ID.

## Run locally

1. Install Python 3.9 or newer.
2. Create and activate a virtual environment.
3. Install dependencies:

   ```sh
   python -m pip install -r requirements.txt
   ```

4. Configure your Groq API key in `.streamlit/secrets.toml`:

   ```toml
   GROQ_API_KEY = "your-groq-api-key"
   ```

   Alternatively, set `GROQ_API_KEY` in your environment.
5. Start Frontier:

   ```sh
   streamlit run app.py
   ```

**Security:** The previously exposed Groq API key must be rotated immediately.
Never commit API keys, `.streamlit/secrets.toml`, or `.env` files.

## Deploy on Streamlit Community Cloud

1. Push this repository to GitHub.
2. In [Streamlit Community Cloud](https://share.streamlit.io/), create an app
   from the repository and select `app.py` as the entry point.
3. In the app’s **Advanced settings → Secrets**, add:

   ```toml
   GROQ_API_KEY = "your-groq-api-key"
   ```

4. Deploy. Community Cloud installs the pinned packages from `requirements.txt`.
