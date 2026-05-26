# 🌌 storyforge — Dribbble-Style Story Generator ✍️

A production-ready creative sandbox that generates conceptual stories based on prompt inputs. Powered by OpenAI's **GPT-2** (124M parameter model) via the **Hugging Face Transformers** pipeline and wrapped in a beautiful, multi-page dashboard styled after **Dribbble's signature design guidelines**.

---

## 🎨 Dribbble-Style UI Enhancements

This project turns a standard machine learning script into a high-fidelity visual designer portal:

1. **Branded Navigation Bar**:
   - Signature Dribbble logo concept (`d`) wrapped in a pink circle, with lowercase links (`inspiration`, `model`, `docs`).
   - A **System Connection Badge** with a pulsing neon dot indicating active CPU or GPU hardware connections.
2. **Hero Presentation Header**:
   - Clean background (`#f8f7f4`) and massive bold headings using the geometric sans-serif **Outfit** font from Google Fonts.
   - High-contrast statistics cards displaying parameter counts, model tags, and backend engines.
3. **Dribbble "Shot" Cards**:
   - Every generated story is formatted as a mockup "shot" card featuring:
     - **Category Tags**: Color-coded badges for `cosmic sci-fi`, `thriller noir`, or `uplifting boost`.
     - **Story Continuation Styling**: The input prompt is displayed in a soft gray italicized font, and the model's generated text is highlighted in dark body text.
     - **Designer Profile**: Visual avatar circle (`SF`), designer badge (`StoryForge AI Pro`), and mock interaction indicators showing view counts and likes (randomized heart indicators).
4. **Form Controls & Sliders**:
   - Input textareas styled as clean white panels with soft gray borders that glow in Dribbble pink (`#ea4c89`) on focus.
   - Sliders and select boxes custom-configured with rose/pink accent colors.
5. **Session Logs Portfolio**:
   - Stacks generated drafts inside a "Session Journal" scroll feed that mirrors a design showcase feed, which can be exported directly.

---

## 🚀 Setup & Execution

### 1. Position into Directory
```bash
cd "AI Story Generator"
```

### 2. Configure Virtual Environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Packages
```bash
pip install -r requirements.txt
```

### 4. Boot Web Application
```bash
python app.py
```

The web server will boot at:
`http://127.0.0.1:7860`

> **Note**: On the very first generation, Hugging Face will download the GPT-2 model weights (~548 MB). Subsequent generations will load instantly from your local cache directory.

---

## 🤗 Hugging Face Spaces Deployment

To deploy this space online:
1. Log in to [Hugging Face](https://huggingface.co/) and click on **New Space**.
2. Select **Gradio** as the Space SDK and choose the **Blank** template.
3. Upload `app.py` and `requirements.txt` to the Files tab.
4. Hugging Face will automatically download dependencies, download the GPT-2 model, and host your live website!
