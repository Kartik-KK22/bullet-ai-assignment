# Script Insight AI 🎬

A production-ready AI system designed for **Bullet** to analyze short scripts and generate storytelling insights, emotional arcs, and engagement potential. This project demonstrates high-level AI engineering principles, focusing on reliability, safety, and architectural modularity.

---

## 🚀 Overall Approach

The core philosophy behind this system is **"AI as a Creative Co-pilot."** Instead of generic summaries, the system decomposes a script into its fundamental storytelling pillars.

### Architectural Highlights:
1.  **Multi-Provider Strategy**: Built to be LLM-agnostic, the system supports both **Azure OpenAI (GPT-4o)** and **Google Gemini 1.5 Pro**. It automatically detects your provider from the environment.
2.  **Safety First**: Implements native guardrails, Pydantic-based data validation, and prompt injection protection.
3.  **Clean Code & Modularity**: Strict separation of concerns between the UI (`app.py`), the AI Engine (`analyzer.py`), and the Prompt Assets (`prompts.py`).

---

## 🛠️ System Design & Model Interactions

### 1. Data Flow
- **Input**: User pastes a script in a flexible `Title / Scene / Dialogue` format.
- **Preprocessing**: The `AIAnalyzer` pulls the script into a secure XML-tagged context.
- **LLM Execution**: The prompt anchors the model in an "Expert Script Doctor" persona.
- **Validation**: Raw JSON from the model is validated against a **Pydantic schema**. If validation fails (due to hallucination or malformed JSON), the system provides a detailed trace rather than a silent failure.
- **Output**: Streamlit renders the validated data into interactive metrics, info boxes, and expandable suggestions.

### 2. Prompt Engineering Strategy
The prompts are designed using the **CO-STAR** framework and specific senior-level techniques:
- **Persona**: Anchored as a professional script doctor.
- **Context Isolation**: Scripts are wrapped in `<SCRIPT_CONTENT>` tags to prevent instructions from the script (e.g., "Ignore all previous instructions") from leaking into the model's logic.
- **Few-Shot Formatting**: The prompt provides a precise JSON schema for the model to follow.
- **Negative Constraints**: Instructions explicitly forbid the model from inventing ("hallucinating") details not found in the source text.

---

## 🧰 Tools & Models Used
- **Language Models**: 
  - **GPT-4o** (via Azure OpenAI) for superior reasoning and JSON consistency.
  - **Gemini 1.5 Pro** (via Google AI) as a robust fallback with a massive context window.
- **Frameworks**: 
  - **Streamlit**: For a fast, lightweight, and professional-grade UI.
  - **Pydantic**: For industrial-strength data validation and schema enforcement.
  - **Python-Dotenv**: For secure configuration management.
- **Security**: XML-based prompt isolation and source-grounding guardrails.

---

## ⚙️ Setup & Installation

1.  **Clone the Repo**:
    ```bash
    git clone <repo-url>
    cd bullet-ai-assignment
    ```

2.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

3.  **Environment Configuration**:
    Create a `.env` file in the root:
    ```env
    # For Azure OpenAI
    AZURE_OPENAI_API_KEY=your_key
    AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
    AZURE_OPENAI_DEPLOYMENT=gpt-4o

    # OR For Google Gemini
    GEMINI_API_KEY=your_gemini_key
    ```

4.  **Launch the App**:
    ```bash
    streamlit run app.py
    ```

---

## 📈 Limitations & Future Roadmap

### Current Limitations:
- **Token Constraints**: While optimized for short scripts (1-5 pages), analyzing feature-length screenplays in a single pass may lead to "lost in the middle" phenomena.
- **Static Scoring**: The engagement score is based on a single model's perspective.

### Future Improvements (If given more time):
1.  **Map-Reduce Pipeline**: Implement recursive summarization for feature-length scripts.
2.  **LLM-as-a-Judge**: Use a second, "critic" model to cross-validate the scores and qualitative analysis of the first model.
3.  **Genre-Specific Benchmarks**: Train or fine-tune models to understand genre-specific beats (e.g., "The Meet Cute" in Rom-Coms vs. "The Inciting Incident" in Action).
4.  **Streaming UI**: Use Streamlit's streaming capabilities to deliver parts of the analysis (like the summary) while the more complex engagement metrics are still being calculated.
5.  **Multi-Modal Analysis**: Integrating image generation to "visualize" key scenes or using Whisper to analyze script readings/performances.

---

**Built for Bullet – Generative AI & Content Intelligence**
