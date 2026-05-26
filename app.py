import os
import torch
import random
import datetime
import gradio as gr
from transformers import pipeline

# -------------------------------------------------------------------------
# 1. Model Initialization
# -------------------------------------------------------------------------
device = 0 if torch.cuda.is_available() else -1
device_type = "CUDA GPU" if device == 0 else "CPU"
device_status = "Accelerated Engine" if device == 0 else "Standard Engine"
device_class = "online" if device == 0 else "online-cpu"
device_text = f"{device_type} Connected"

print(f"Loading GPT-2 model on device: {device_type}...")
try:
    generator = pipeline(
        "text-generation",
        model="gpt2",
        device=device
    )
    print("Model loaded successfully!")
except Exception as e:
    print(f"Error loading model: {e}")
    generator = None

# -------------------------------------------------------------------------
# 2. Dribbble-Style HTML UI Components
# -------------------------------------------------------------------------
placeholder_html = """
<div class="dribbble-shot-card" style="text-align: center; color: #9e9ea7; padding: 4.5rem 1.5rem; justify-content: center; align-items: center; border-style: dashed; border-width: 2px;">
    <svg style="width: 56px; height: 56px; margin-bottom: 1.25rem; opacity: 0.35; color: #ea4c89;" fill="none" stroke="currentColor" stroke-width="1.5" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
        <path stroke-linecap="round" stroke-linejoin="round" d="M12 6.042A8.967 8.967 0 006 3.75c-1.052 0-2.062.18-3 .512v14.25A8.987 8.987 0 016 18c2.305 0 4.408.867 6 2.292m0-14.25a8.966 8.966 0 016-2.292c1.052 0 2.062.18 3 .512v14.25A8.987 8.987 0 0018 18a8.967 8.967 0 00-6 2.292m0-14.25v14.25"></path>
    </svg>
    <p style="font-size: 1.25rem; font-weight: 700; color: #0d0c22; margin: 0;">No creative shots generated</p>
    <p style="font-size: 0.95rem; margin-top: 0.35rem; max-width: 320px; opacity: 0.8; line-height: 1.5;">
        Enter a prompt starter, select a design category on the left, and click "Generate Story" to create a fresh narrative shot.
    </p>
</div>
"""

empty_history_html = """
<div class="dribbble-shot-card" style="text-align: center; color: #9e9ea7; padding: 5rem 1.5rem; justify-content: center; align-items: center; border-style: dashed; border-width: 2px;">
    <svg style="width: 52px; height: 52px; margin-bottom: 1.25rem; opacity: 0.35; color: #ea4c89;" fill="none" stroke="currentColor" stroke-width="1.5" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
        <path stroke-linecap="round" stroke-linejoin="round" d="M12 6v6h4.5m4.5 0a9 9 0 11-18 0 9 9 0 0118 0z"></path>
    </svg>
    <p style="font-size: 1.15rem; font-weight: 700; color: #0d0c22; margin: 0;">Session journal is empty</p>
    <p style="font-size: 0.9rem; margin-top: 0.25rem; max-width: 280px; opacity: 0.8; line-height: 1.5;">
        Your generated story history will accumulate here like a designer portfolio grid.
    </p>
</div>
"""

navbar_html = f"""
<div class="navbar">
    <div class="nav-logo">
        <span class="nav-icon">d</span>
        <span class="nav-title">storyforge</span>
    </div>
    <div class="nav-links">
        <a href="#" class="nav-link active">Inspiration</a>
        <a href="https://huggingface.co/gpt2" target="_blank" class="nav-link">Model</a>
        <a href="https://huggingface.co/docs/transformers" target="_blank" class="nav-link">Docs</a>
    </div>
    <div class="nav-status">
        <span class="status-dot {device_class}"></span>
        <span class="status-text">{device_text}</span>
    </div>
</div>
"""

hero_html = """
<div class="hero-section">
    <div class="hero-content">
        <span class="hero-badge">✨ Dribbble-Inspired Creative Sandbox</span>
        <h2>Explore & Design narrative concepts.</h2>
        <p>Unlock structured sci-fi epics, horror stories, or morning motivation using OpenAI's classical GPT-2 model. Custom-crafted into visual designer cards.</p>
    </div>
    <div class="hero-stats">
        <div class="stat-card">
            <div class="stat-num">124M</div>
            <div class="stat-label">Weights</div>
        </div>
        <div class="stat-card">
            <div class="stat-num">GPT-2</div>
            <div class="stat-label">Model</div>
        </div>
        <div class="stat-card">
            <div class="stat-num">PyTorch</div>
            <div class="stat-label">Core</div>
        </div>
    </div>
</div>
"""

# -------------------------------------------------------------------------
# 3. Custom CSS Design System
# -------------------------------------------------------------------------
custom_css = """
/* Page Setup */
body, .gradio-container {
    background-color: #f8f7f4 !important;
    font-family: 'Outfit', 'Inter', sans-serif !important;
}
.dark body, .dark .gradio-container {
    background-color: #0d0c22 !important;
}

/* Dribbble Style Navbar */
.navbar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    background: #ffffff;
    border: 1px solid #e7e7e9;
    padding: 0.85rem 2rem;
    border-radius: 9999px;
    margin-bottom: 2rem;
    box-shadow: 0 4px 20px rgba(13, 12, 34, 0.015);
}
.dark .navbar {
    background: #1e1e24;
    border-color: #2f2f37;
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.2);
}
.nav-logo {
    display: flex;
    align-items: center;
    gap: 0.5rem;
}
.nav-icon {
    font-size: 1.1rem;
    font-weight: 900;
    font-family: 'Mona Sans', 'Inter', sans-serif;
    background: #ea4c89;
    width: 28px;
    height: 28px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    color: white;
}
.nav-title {
    font-weight: 800;
    font-size: 1.35rem;
    color: #0d0c22 !important;
    letter-spacing: -0.04em;
}
.dark .nav-title {
    color: #ffffff !important;
}
.nav-links {
    display: flex;
    gap: 2rem;
    align-items: center;
}
.nav-link {
    font-weight: 600;
    color: #9e9ea7;
    text-decoration: none;
    transition: color 0.2s ease;
    font-size: 0.95rem;
}
.dark .nav-link {
    color: #9e9ea7;
}
.nav-link:hover, .nav-link.active {
    color: #0d0c22;
}
.dark .nav-link:hover, .dark .nav-link.active {
    color: #ffffff;
}
.nav-status {
    display: flex;
    align-items: center;
    gap: 0.5rem;
    background: #f3f3f4;
    padding: 0.5rem 1rem;
    border-radius: 9999px;
    border: 1px solid #e7e7e9;
}
.dark .nav-status {
    background: #1e1e24;
    border-color: #2f2f37;
}
.status-dot {
    width: 8px;
    height: 8px;
    border-radius: 50%;
}
.status-dot.online {
    background-color: #ea4c89;
    box-shadow: 0 0 8px #ea4c89;
    animation: pulse 2.2s infinite;
}
.status-dot.online-cpu {
    background-color: #3b82f6;
    box-shadow: 0 0 8px #3b82f6;
    animation: pulse-cpu 2.2s infinite;
}
.status-text {
    font-size: 0.8rem;
    font-weight: 700;
    color: #0d0c22;
}
.dark .status-text {
    color: #ffffff;
}

@keyframes pulse {
    0% { transform: scale(0.95); box-shadow: 0 0 0 0 rgba(234, 76, 137, 0.7); }
    70% { transform: scale(1); box-shadow: 0 0 0 6px rgba(234, 76, 137, 0); }
    100% { transform: scale(0.95); box-shadow: 0 0 0 0 rgba(234, 76, 137, 0); }
}
@keyframes pulse-cpu {
    0% { transform: scale(0.95); box-shadow: 0 0 0 0 rgba(59, 130, 246, 0.7); }
    70% { transform: scale(1); box-shadow: 0 0 0 6px rgba(59, 130, 246, 0); }
    100% { transform: scale(0.95); box-shadow: 0 0 0 0 rgba(59, 130, 246, 0); }
}

/* Dribbble Style Hero Banner */
.hero-section {
    display: flex;
    justify-content: space-between;
    align-items: center;
    background: #ffffff;
    border: 1px solid #e7e7e9;
    padding: 3rem 2.5rem;
    border-radius: 24px;
    margin-bottom: 2.5rem;
    gap: 3rem;
    box-shadow: 0 4px 30px rgba(13, 12, 34, 0.015);
}
.dark .hero-section {
    background: #1e1e24;
    border-color: #2f2f37;
}
.hero-content {
    max-width: 60%;
}
@media (max-width: 768px) {
    .hero-content {
        max-width: 100%;
    }
}
.hero-badge {
    background: rgba(234, 76, 137, 0.08);
    color: #ea4c89;
    padding: 0.4rem 0.9rem;
    border-radius: 9999px;
    font-size: 0.75rem;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    display: inline-block;
    margin-bottom: 1rem;
}
.hero-content h2 {
    font-size: 2.75rem !important;
    font-weight: 900 !important;
    margin: 0 0 1rem 0 !important;
    color: #0d0c22 !important;
    letter-spacing: -0.04em !important;
    line-height: 1.15 !important;
}
.dark .hero-content h2 {
    color: #ffffff !important;
}
.hero-content p {
    font-size: 1.15rem !important;
    color: #9e9ea7 !important;
    margin: 0 !important;
    line-height: 1.65 !important;
    font-weight: 500 !important;
}
.hero-stats {
    display: flex;
    gap: 1.25rem;
}
.stat-card {
    background: #f8f7f4;
    border: 1px solid #e7e7e9;
    padding: 1.5rem 1.25rem;
    border-radius: 16px;
    text-align: center;
    min-width: 120px;
    transition: transform 0.2s ease;
}
.stat-card:hover {
    transform: translateY(-2px);
}
.dark .stat-card {
    background: #13131a;
    border-color: #2f2f37;
}
.stat-num {
    font-size: 1.75rem;
    font-weight: 800;
    color: #ea4c89;
    letter-spacing: -0.03em;
}
.stat-label {
    font-size: 0.75rem;
    color: #9e9ea7;
    font-weight: 700;
    margin-top: 0.3rem;
    text-transform: uppercase;
    letter-spacing: 0.05em;
}

/* Tab Panels & Accordions */
.tabs {
    border-bottom: 1px solid #e7e7e9 !important;
}
.tabitem {
    background: transparent !important;
    border: none !important;
}

/* Customizing inputs to be Dribbble-style */
input, textarea, select {
    background-color: #ffffff !important;
    border: 1px solid #e7e7e9 !important;
    border-radius: 12px !important;
    padding: 0.85rem 1rem !important;
    color: #0d0c22 !important;
    font-size: 1rem !important;
    font-weight: 500 !important;
    box-shadow: none !important;
    transition: all 0.2s ease !important;
}
.dark input, .dark textarea, .dark select {
    background-color: #1e1e24 !important;
    border-color: #2f2f37 !important;
    color: #ffffff !important;
}
input:focus, textarea:focus, select:focus {
    border-color: #ea4c89 !important;
    box-shadow: 0 0 0 4px rgba(234, 76, 137, 0.1) !important;
}

/* Customizing Sliders */
.gradio-slider input[type=range] {
    accent-color: #ea4c89 !important;
}

/* Customizing Dropdowns */
.gradio-dropdown {
    border-color: #e7e7e9 !important;
}

/* Buttons System */
.btn-primary {
    background: #ea4c89 !important;
    color: #ffffff !important;
    border: none !important;
    border-radius: 9999px !important;
    font-weight: 700 !important;
    font-size: 0.95rem !important;
    padding: 0.85rem 2rem !important;
    cursor: pointer !important;
    box-shadow: 0 8px 20px rgba(234, 76, 137, 0.15) !important;
    transition: all 0.25s ease !important;
}
.btn-primary:hover {
    background: #f082ac !important;
    transform: translateY(-2px);
    box-shadow: 0 12px 24px rgba(234, 76, 137, 0.25) !important;
}
.btn-secondary {
    background: #ffffff !important;
    color: #3d3d4e !important;
    border: 1px solid #e7e7e9 !important;
    border-radius: 9999px !important;
    font-weight: 700 !important;
    font-size: 0.95rem !important;
    padding: 0.85rem 2rem !important;
    cursor: pointer !important;
    transition: all 0.25s ease !important;
}
.btn-secondary:hover {
    background: #f3f3f4 !important;
    border-color: #0d0c22 !important;
}
.dark .btn-secondary {
    background: #1e1e24 !important;
    color: #ffffff !important;
    border-color: #2f2f37 !important;
}
.dark .btn-secondary:hover {
    background: #2f2f37 !important;
    border-color: #ffffff !important;
}

/* Examples styling to match Dribbble tags list */
.gr-examples {
    border: none !important;
    background: transparent !important;
    padding: 0 !important;
}
.gr-examples-table {
    border-collapse: separate !important;
    border-spacing: 0 8px !important;
}
.gr-examples-row {
    background: #ffffff !important;
    border: 1px solid #e7e7e9 !important;
    border-radius: 12px !important;
    box-shadow: 0 2px 8px rgba(0,0,0,0.01) !important;
    transition: transform 0.2s ease !important;
}
.gr-examples-row:hover {
    transform: translateY(-2px) !important;
    border-color: #ea4c89 !important;
}

/* Dribbble Shot Card Elements */
.dribbble-shot-card {
    background: #ffffff;
    border: 1px solid #e7e7e9;
    border-radius: 16px;
    padding: 1.5rem;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.025);
    transition: transform 0.25s cubic-bezier(0.02, 1.01, 0.94, 1), box-shadow 0.25s ease;
    display: flex;
    flex-direction: column;
    gap: 1.25rem;
}
.dribbble-shot-card:hover {
    transform: translateY(-4px);
    box-shadow: 0 20px 32px rgba(13, 12, 34, 0.05);
    border-color: #ea4c89;
}
.dark .dribbble-shot-card {
    background: #1e1e24;
    border-color: #2f2f37;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.2);
}
.dark .dribbble-shot-card:hover {
    box-shadow: 0 20px 30px rgba(0, 0, 0, 0.4);
    border-color: #ea4c89;
}
.shot-meta-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
}
.shot-badge {
    padding: 0.35rem 0.85rem;
    border-radius: 20px;
    font-size: 0.72rem;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.04em;
}
.badge-space-story {
    background: #e3f2fd;
    color: #0d47a1;
}
.badge-horror-story {
    background: #ffebee;
    color: #c62828;
}
.badge-motivational-paragraph {
    background: #fff8e1;
    color: #f57f17;
}
.badge-none {
    background: #f5f5f7;
    color: #3d3d4e;
}
.shot-option-num {
    font-size: 0.8rem;
    color: #9e9ea7;
    font-weight: 700;
}
.shot-body {
    min-height: 80px;
}
.shot-text {
    font-size: 1.05rem;
    line-height: 1.7;
    color: #2d2d3f;
    font-family: 'Outfit', 'Inter', sans-serif;
}
.dark .shot-text {
    color: #e3e3e3;
}
.shot-prompt-highlight {
    color: #9e9ea7;
    font-weight: 600;
    margin-right: 0.35rem;
}
.shot-footer {
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-top: 1px solid #f3f3f4;
    padding-top: 1rem;
    margin-top: 0.5rem;
}
.dark .shot-footer {
    border-color: #2f2f37;
}
.designer-profile {
    display: flex;
    align-items: center;
    gap: 0.6rem;
}
.designer-avatar {
    width: 30px;
    height: 30px;
    border-radius: 50%;
    background: #ea4c89;
    color: white;
    font-size: 0.75rem;
    font-weight: 800;
    display: flex;
    align-items: center;
    justify-content: center;
    letter-spacing: -0.05em;
}
.designer-info {
    display: flex;
    align-items: center;
    gap: 0.4rem;
}
.designer-name {
    font-size: 0.85rem;
    font-weight: 800;
    color: #0d0c22;
}
.dark .designer-name {
    color: #ffffff;
}
.designer-pro-badge {
    background: #ea4c89;
    color: white;
    font-size: 0.6rem;
    font-weight: 800;
    padding: 0.05rem 0.25rem;
    border-radius: 3px;
}
.shot-interactions {
    display: flex;
    gap: 0.8rem;
    align-items: center;
}
.interaction-item {
    display: flex;
    align-items: center;
    gap: 0.3rem;
    color: #9e9ea7;
    font-size: 0.8rem;
    font-weight: 700;
}
.interaction-item .icon {
    width: 15px;
    height: 15px;
}
.interaction-item:hover {
    color: #0d0c22;
}
.dark .interaction-item:hover {
    color: #ffffff;
}
.interaction-item.pink-heart:hover {
    color: #ea4c89;
}
.interaction-item.pink-heart:hover .icon {
    fill: #ea4c89;
}

/* Preset Details Grid */
.preset-explorer {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
    gap: 2rem;
    margin-top: 1.5rem;
}
.explorer-card {
    background: white;
    border: 1px solid #e7e7e9;
    border-radius: 16px;
    padding: 2rem;
    box-shadow: 0 4px 15px rgba(0,0,0,0.01);
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    transition: transform 0.25s cubic-bezier(0.02, 1.01, 0.94, 1), border-color 0.2s ease;
}
.explorer-card:hover {
    transform: translateY(-4px);
    border-color: #ea4c89;
    box-shadow: 0 12px 25px rgba(13, 12, 34, 0.03);
}
.dark .explorer-card {
    background: #1e1e24;
    border-color: #2f2f37;
}
.explorer-badge {
    padding: 0.35rem 0.75rem;
    border-radius: 20px;
    font-size: 0.7rem;
    font-weight: 800;
    text-transform: uppercase;
    align-self: flex-start;
    margin-bottom: 1.25rem;
    letter-spacing: 0.05em;
}
.explorer-badge.space {
    background: #e3f2fd;
    color: #0d47a1;
}
.explorer-badge.horror {
    background: #ffebee;
    color: #c62828;
}
.explorer-badge.motivation {
    background: #fff8e1;
    color: #f57f17;
}
.explorer-card h3 {
    font-size: 1.35rem !important;
    font-weight: 800 !important;
    margin: 0 0 0.75rem 0 !important;
    color: #0d0c22;
}
.dark .explorer-card h3 {
    color: #ffffff;
}
.explorer-card p {
    font-size: 0.95rem;
    color: #5c5c6d;
    line-height: 1.6;
    margin-bottom: 1.5rem;
}
.dark .explorer-card p {
    color: #9e9ea7;
}
.explorer-params {
    display: flex;
    justify-content: space-between;
    border-top: 1px solid #f3f3f4;
    padding-top: 1.25rem;
    font-size: 0.85rem;
    color: #5c5c6d;
}
.dark .explorer-params {
    border-color: #2f2f37;
    color: #9e9ea7;
}

/* Diagnostics grid */
.diag-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
    gap: 1.5rem;
    margin-top: 1.5rem;
}
.diag-card {
    background: white;
    border: 1px solid #e7e7e9;
    border-radius: 16px;
    padding: 2rem 1.5rem;
    text-align: center;
    box-shadow: 0 4px 15px rgba(0,0,0,0.01);
    transition: transform 0.25s cubic-bezier(0.02, 1.01, 0.94, 1), border-color 0.2s ease;
}
.diag-card:hover {
    transform: translateY(-4px);
    border-color: #ea4c89;
}
.dark .diag-card {
    background: #1e1e24;
    border-color: #2f2f37;
}
.diag-icon {
    font-size: 2.4rem;
    margin-bottom: 1rem;
}
.diag-card h3 {
    font-size: 0.8rem !important;
    font-weight: 700 !important;
    color: #9e9ea7 !important;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    margin: 0 0 0.75rem 0 !important;
}
.diag-val {
    font-size: 1.4rem;
    font-weight: 800;
    color: #0d0c22;
    margin: 0 0 0.35rem 0;
}
.dark .diag-val {
    color: #ffffff;
}
.diag-sub {
    font-size: 0.8rem;
    color: #9e9ea7;
}

/* Session History Items */
.history-card-item {
    background: #ffffff;
    border: 1px solid #e7e7e9;
    border-radius: 16px;
    padding: 1.5rem;
    box-shadow: 0 2px 10px rgba(0,0,0,0.01);
    transition: border-color 0.2s ease;
}
.history-card-item:hover {
    border-color: #ea4c89;
}
.dark .history-card-item {
    background: #1e1e24;
    border-color: #2f2f37;
}
.dark .history-card-item:hover {
    border-color: #ea4c89;
}
.history-card-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 0.75rem;
    border-bottom: 1px solid #f3f3f4;
    padding-bottom: 0.5rem;
}
.dark .history-card-header {
    border-color: #2f2f37;
}
.history-timestamp {
    font-size: 0.75rem;
    color: #9e9ea7;
    font-weight: 600;
}
.history-card-prompt {
    font-size: 0.88rem;
    color: #5c5c6d;
    margin-bottom: 0.75rem;
}
.dark .history-card-prompt {
    color: #9e9ea7;
}
.history-card-text {
    font-size: 0.98rem;
    line-height: 1.6;
    color: #2d2d3f;
}
.dark .history-card-text {
    color: #cbd5e1;
}
"""

# -------------------------------------------------------------------------
# 4. Formatter helper for session history
# -------------------------------------------------------------------------
def format_history_html(history):
    """
    Renders the session history list into structured Dribbble history cards.
    """
    if not history:
        return empty_history_html
        
    html = '<div style="display: flex; flex-direction: column; gap: 1.25rem; max-height: 520px; overflow-y: auto; padding-right: 0.5rem;">'
    for idx, item in enumerate(reversed(history)):
        genre_badge = f'<span class="badge shot-badge badge-{item["genre"].lower().replace(" ", "-")}">{item["genre"]}</span>'
        html += f"""
        <div class="history-card-item">
            <div class="history-card-header">
                <div>
                    <span style="font-weight: 800; color: #ea4c89; font-size: 0.95rem;">Shot #{len(history) - idx}</span>
                    {genre_badge}
                </div>
                <span class="history-timestamp">🕒 {item["time"]}</span>
            </div>
            <div class="history-card-prompt"><strong>Prompt starter:</strong> <em>"{item["prompt"]}"</em></div>
            <div style="margin-top: 0.5rem; padding: 0.75rem 1rem; border-radius: 8px; background: #f8f7f4; border: 1px solid #e7e7e9;">
                <div class="history-card-text">{item["text"]}</div>
            </div>
        </div>
        """
    html += '</div>'
    return html

# -------------------------------------------------------------------------
# 5. Core Generation Controller
# -------------------------------------------------------------------------
def generate_stories(prompt, story_type, max_length, num_return_sequences, temperature, history):
    """
    Core generation controller returning Dribbble styled cards and updating state.
    """
    if not prompt or not prompt.strip():
        return (
            """
            <div style="background-color: #fff8e1; border: 1px solid #ffe082; padding: 1.25rem; border-radius: 12px; color: #b78103; display: flex; align-items: center; gap: 0.5rem;">
                <strong>⚠️ Input Required:</strong> Please write a prompt starter or load one of the preset templates below.
            </div>
            """,
            history,
            format_history_html(history),
            gr.update(visible=False)
        )

    if generator is None:
        return (
            """
            <div style="background-color: #ffebee; border: 1px solid #ffcdd2; padding: 1.25rem; border-radius: 12px; color: #c62828;">
                <strong>🛑 System Error:</strong> GPT-2 text generation pipeline failed to load. Please inspect local console logs.
            </div>
            """,
            history,
            format_history_html(history),
            gr.update(visible=False)
        )

    clean_prompt = prompt.strip()
    
    if story_type == "Space Story":
        formatted_prompt = f"In the deep silence of outer space, {clean_prompt}"
    elif story_type == "Horror Story":
        formatted_prompt = f"One dark and chilling night, {clean_prompt}"
    elif story_type == "Motivational Paragraph":
        formatted_prompt = f"Remember that success begins with a single step. {clean_prompt}"
    else:
        formatted_prompt = clean_prompt

    try:
        pad_token_id = generator.tokenizer.eos_token_id
        
        # Inference call
        outputs = generator(
            formatted_prompt,
            max_length=int(max_length),
            num_return_sequences=int(num_return_sequences),
            temperature=float(temperature),
            do_sample=True if float(temperature) > 0.0 else False,
            pad_token_id=pad_token_id,
            truncation=True,
            repetition_penalty=1.2
        )
        
        html_output = '<div style="display: grid; grid-template-columns: 1fr; gap: 1.5rem;">'
        export_text = f"=== STORYFORGE AI DESIGN SHOT ===\nDate: {datetime.datetime.now().strftime('%Y-%m-%d %I:%M %p')}\nGenre: {story_type}\nPrompt: {clean_prompt}\n" + "="*45 + "\n\n"
        
        history_text_accum = ""
        
        for idx, item in enumerate(outputs):
            generated_text = item['generated_text']
            
            if generated_text.startswith(formatted_prompt):
                prompt_part = formatted_prompt
                continuation_part = generated_text[len(formatted_prompt):]
            else:
                prompt_part = clean_prompt
                continuation_part = generated_text[len(clean_prompt):]
            
            # Format clean strings for display
            prompt_str = prompt_part.strip()
            cont_str = continuation_part.strip()
            
            # Category badges
            genre_class = story_type.lower().replace(" ", "-")
            genre_label = story_type if story_type != "None" else "Creative Concept"
            
            # Random mock numbers to mimic Dribbble shot catalog statistics
            likes = random.randint(140, 980)
            views = round(likes * random.uniform(8.5, 12.0))
            
            # HTML for dribbble cards
            html_output += f"""
            <div class="dribbble-shot-card">
                <div class="shot-meta-header">
                    <span class="shot-badge badge-{genre_class}">{genre_label}</span>
                    <span class="shot-option-num">Concept Option #{idx + 1}</span>
                </div>
                <div class="shot-body">
                    <p class="shot-text">
                        <span class="shot-prompt-highlight">{prompt_str}</span>{cont_str}
                    </p>
                </div>
                <div class="shot-footer">
                    <div class="designer-profile">
                        <div class="designer-avatar">SF</div>
                        <div class="designer-info">
                            <span class="designer-name">StoryForge AI</span>
                            <span class="designer-pro-badge">PRO</span>
                        </div>
                    </div>
                    <div class="shot-interactions">
                        <span class="interaction-item">
                            <svg class="icon" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
                                <path stroke-linecap="round" stroke-linejoin="round" d="M2.036 12.322a1.012 1.012 0 010-.639C3.423 7.51 7.36 4.5 12 4.5c4.638 0 8.573 3.007 9.963 7.178.07.207.07.431 0 .639C20.577 16.49 16.64 19.5 12 19.5c-4.638 0-8.573-3.007-9.963-7.178z"></path>
                                <path stroke-linecap="round" stroke-linejoin="round" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z"></path>
                            </svg>
                            <span>{views}</span>
                        </span>
                        <span class="interaction-item pink-heart">
                            <svg class="icon" fill="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
                                <path d="M11.645 20.91l-.007-.003-.022-.012a15.247 15.247 0 01-.383-.218 25.18 25.18 0 01-4.244-3.17C4.688 15.36 2.25 12.174 2.25 8.25 2.25 5.322 4.714 3 7.688 3A5.5 5.5 0 0112 5.052 5.5 5.5 0 0116.313 3c2.973 0 5.437 2.322 5.437 5.25 0 3.925-2.438 7.111-4.739 9.256a25.175 25.175 0 01-4.244 3.17 15.247 15.247 0 01-.383.219l-.022.012-.007.004-.003.001a.752.752 0 01-.704 0l-.003-.001z"></path>
                            </svg>
                            <span>{likes}</span>
                        </span>
                    </div>
                </div>
            </div>
            """
            
            export_text += f"OPTION {idx + 1}:\n{prompt_str} {cont_str}\n\n"
            history_text_accum += f"Story {idx + 1}: {prompt_str} <strong>{cont_str}</strong><br><br>"
            
        html_output += '</div>'
        
        # Save session history
        timestamp = datetime.datetime.now().strftime("%I:%M:%S %p")
        history.append({
            "prompt": clean_prompt,
            "genre": story_type,
            "text": history_text_accum[:-8] if history_text_accum.endswith("<br><br>") else history_text_accum,
            "time": timestamp
        })
        
        # Write temporary export file
        import tempfile
        temp_dir = tempfile.gettempdir()
        file_path = os.path.join(temp_dir, "storyforge_dribbble_export.txt")
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(export_text)
            
        return html_output, history, format_history_html(history), file_path, gr.update(visible=True)
        
    except Exception as e:
        return (
            f"""
            <div style="background-color: #ffebee; border: 1px solid #ffcdd2; padding: 1.25rem; border-radius: 12px; color: #c62828;">
                <strong>❌ Generation Exception:</strong> {str(e)}
            </div>
            """,
            history,
            format_history_html(history),
            gr.update(visible=False)
        )

# -------------------------------------------------------------------------
# 6. Dribbble Theme Configuration
# -------------------------------------------------------------------------
# We use a simple Soft Theme with the Google Font 'Outfit'.
# All specific Dribbble branding overrides (colors, radii, and shadows) are 
# handled in the custom_css block to prevent TypeError crashes on different Gradio versions.
app_theme = gr.themes.Soft(
    primary_hue="pink",
    secondary_hue="rose",
    neutral_hue="slate",
    font=[gr.themes.GoogleFont("Outfit"), "sans-serif"]
)

# -------------------------------------------------------------------------
# 7. Interface Build
# -------------------------------------------------------------------------
with gr.Blocks(theme=app_theme, css=custom_css, title="storyforge - Creative Sandbox") as demo:
    
    # Session state
    session_history = gr.State(value=[])
    
    # Top navbar
    gr.HTML(navbar_html)
    
    # Landing hero banner
    gr.HTML(hero_html)
    
    # Navigation tabs
    with gr.Tabs():
        
        # TAB 1: WORKSHOP
        with gr.TabItem("🎨 Workshop"):
            with gr.Row():
                # Input controls column
                with gr.Column(scale=5):
                    gr.Markdown("### ⚙️ Adjust Settings")
                    
                    # Prompt text box
                    prompt_input = gr.Textbox(
                        label="Prompt Starter",
                        placeholder="Write a creative concept hook...",
                        lines=4,
                        max_lines=6,
                    )
                    
                    # Category alignment dropdown
                    story_type_dropdown = gr.Dropdown(
                        label="Design Category",
                        choices=["None", "Space Story", "Horror Story", "Motivational Paragraph"],
                        value="Space Story"
                    )
                    
                    # Collapsible configuration accordion
                    with gr.Accordion("🛠️ Fine-Tune Parameters", open=False):
                        max_length_slider = gr.Slider(
                            label="Max Output Size (Tokens)",
                            minimum=30,
                            maximum=300,
                            value=100,
                            step=10,
                            info="Longer limits increase generation delay."
                        )
                        
                        temperature_slider = gr.Slider(
                            label="Creativity (Temperature)",
                            minimum=0.1,
                            maximum=1.5,
                            value=0.8,
                            step=0.1,
                            info="Low = focused; High = creative & conceptual."
                        )
                        
                        num_return_seq_slider = gr.Slider(
                            label="Return Variations",
                            minimum=1,
                            maximum=3,
                            value=1,
                            step=1,
                            info="Generate up to 3 separate story alternates."
                        )

                    # Submissions layout
                    with gr.Row():
                        clear_btn = gr.Button("Clear inputs", variant="secondary", elem_classes=["btn-secondary"])
                        generate_btn = gr.Button("Generate Story ✨", variant="primary", elem_classes=["btn-primary"])
                    
                    # Quick tags block simulating design tags
                    gr.Markdown("### 💡 Inspiration Prompts")
                    gr.Examples(
                        examples=[
                            ["In the year 2050, robots started", "Space Story"],
                            ["One night, I heard footsteps behind me", "Horror Story"],
                            ["Success begins when you refuse to give up", "Motivational Paragraph"],
                        ],
                        inputs=[prompt_input, story_type_dropdown],
                        label="Click a starter concept to edit"
                    )

                # Output preview column
                with gr.Column(scale=6):
                    gr.Markdown("### 📖 Canvas Shots")
                    output_display = gr.HTML(
                        value=placeholder_html,
                    )
                    
                    # Interactive download block
                    download_widget = gr.File(
                        label="📥 Save Story Shot (.txt)",
                        visible=False
                    )

        # TAB 2: PORTFOLIO JOURNAL
        with gr.TabItem("📋 Portfolio Journal"):
            with gr.Row():
                with gr.Column():
                    gr.Markdown("### 📚 Session Log Stream")
                    gr.Markdown("Review, copy, and track your conceptual shots. Clears when refreshing the page.")
                    
                    history_display = gr.HTML(value=empty_history_html)
                    clear_history_btn = gr.Button("Wipe Portfolio Archive", variant="secondary", elem_classes=["btn-secondary"])

        # TAB 3: CATEGORIES GUIDE
        with gr.TabItem("💡 Categories Guide"):
            gr.Markdown("### 📖 Preset Design Cues")
            gr.Markdown("How we format parameters to align model continuation styles.")
            
            gr.HTML("""
            <div class="preset-explorer">
                <div class="explorer-card">
                    <div>
                        <span class="explorer-badge space">🌌 Cosmic Sci-Fi</span>
                        <h3>Space Adventures</h3>
                        <p>Injects astronaut scenarios, interstellar deep-space journeys, and cosmic occurrences. High temperature provides wider narrative routes.</p>
                    </div>
                    <div class="explorer-params">
                        <span>🌡️ Temp: <strong>0.8 - 1.1</strong></span>
                        <span>📏 Size: <strong>100+ tokens</strong></span>
                    </div>
                </div>
                <div class="explorer-card">
                    <div>
                        <span class="explorer-badge horror">👻 Thriller Noir</span>
                        <h3>Haunted Horror</h3>
                        <p>Guides prompts into dark, suspicious settings and supernatural scripts. Higher temperature generates unpredictable cliffhangers.</p>
                    </div>
                    <div class="explorer-params">
                        <span>🌡️ Temp: <strong>0.9 - 1.3</strong></span>
                        <span>📏 Size: <strong>80+ tokens</strong></span>
                    </div>
                </div>
                <div class="explorer-card">
                    <div>
                        <span class="explorer-badge motivation">⚡ Uplifting Boost</span>
                        <h3>Inspirational Text</h3>
                        <p>Aligns completions to create positive quotes, life-lesson sentences, and focus boosters. Lower temperature forces high structural focus.</p>
                    </div>
                    <div class="explorer-params">
                        <span>🌡️ Temp: <strong>0.4 - 0.7</strong></span>
                        <span>📏 Size: <strong>60+ tokens</strong></span>
                    </div>
                </div>
            </div>
            """)

        # TAB 4: ARCHITECTURE METRICS
        with gr.TabItem("🔬 Architecture Specs"):
            gr.Markdown("### ⚙️ Deep Learning Engine Diagnostics")
            gr.Markdown("Specifications of the transformer weights, active backends, and vocabulary tokenizers.")
            
            gr.HTML(f"""
            <div class="diag-grid">
                <div class="diag-card">
                    <div class="diag-icon">🧠</div>
                    <h3>Engine ID</h3>
                    <p class="diag-val">gpt2</p>
                    <span class="diag-sub">Hugging Face Causal LM</span>
                </div>
                <div class="diag-card">
                    <div class="diag-icon">⚡</div>
                    <h3>Runtime Accelerator</h3>
                    <p class="diag-val">{device_type}</p>
                    <span class="diag-sub">{device_status}</span>
                </div>
                <div class="diag-card">
                    <div class="diag-icon">📊</div>
                    <h3>Model Size</h3>
                    <p class="diag-val">124 Million</p>
                    <span class="diag-sub">Base Parameters Weights</span>
                </div>
                <div class="diag-card">
                    <div class="diag-icon">🧩</div>
                    <h3>Tokenizing Method</h3>
                    <p class="diag-val">Byte-Level BPE</p>
                    <span class="diag-sub">Vocabulary: 50,257 tokens</span>
                </div>
            </div>
            """)
            
            # Simple educational guide
            with gr.Accordion("🎓 Causal Text Completion Guide", open=True):
                gr.Markdown("""
                ### Understanding Base Completion Models (GPT-2)
                1. **Causal Next-Word Prediction**: GPT-2 operates by predicting the single next word in a sequence. It assigns probabilities to every word in its 50k token vocabulary and selects the next one based on your settings.
                
                2. **Why context cues (prefixes) are vital**: Unlike newer instruction models (e.g. ChatGPT) that follow command prompts like *"write me a story"*, base models like GPT-2 continue the text exactly as started. If you write *"Write a horror story"* it might continue writing *"and publish it on Amazon Kindle"*. Prepending *"One dark and chilling night..."* forces it to continue in story mode.
                
                3. **Adjusting Sliders**:
                   - **Temperature**: Higher settings make the probability curve flatter, introducing rare tokens (increases creativity but can lead to rambling).
                   - **Repetition Penalty**: Tells the model to avoid generating tokens that have appeared recently, breaking infinite phrase loops.
                """)

    # Footer
    gr.HTML("""
        <div style="text-align: center; margin-top: 3.5rem; padding-top: 1.5rem; border-top: 1px solid #e7e7e9; font-size: 0.85rem; color: #9e9ea7; font-weight: 600;">
            Developed for Hugging Face Spaces & Local Server | Powered by Hugging Face <a href="https://huggingface.co/gpt2" target="_blank" style="color: #ea4c89; text-decoration: underline;">gpt2</a> Causal LM
        </div>
    """)

    # -------------------------------------------------------------------------
    # 8. Event Bindings
    # -------------------------------------------------------------------------
    generate_btn.click(
        fn=generate_stories,
        inputs=[
            prompt_input,
            story_type_dropdown,
            max_length_slider,
            num_return_seq_slider,
            temperature_slider,
            session_history
        ],
        outputs=[
            output_display,
            session_history,
            history_display,
            download_widget
        ]
    )
    
    # Inputs reset
    def reset_inputs():
        return "", "Space Story", 100, 1, 0.8, placeholder_html, gr.update(visible=False)
        
    clear_btn.click(
        fn=reset_inputs,
        inputs=[],
        outputs=[
            prompt_input,
            story_type_dropdown,
            max_length_slider,
            num_return_seq_slider,
            temperature_slider,
            output_display,
            download_widget
        ]
    )

    # History reset
    def reset_history():
        return [], empty_history_html

    clear_history_btn.click(
        fn=reset_history,
        inputs=[],
        outputs=[
            session_history,
            history_display
        ]
    )

# Run server
if __name__ == "__main__":
    demo.launch()
