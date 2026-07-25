"""
Gen AI PM Assistant
--------------------
A local command-line tool that uses a LOCAL Llama 3.3 model (via Ollama) to
help project managers turn raw notes and data into polished PM artifacts:

  1. Meeting minutes (from raw notes)
  2. Status report executive summary (from raw status data)
  3. Risk register (from a project description)
  4. Stakeholder message rewriter (same update, multiple audiences)
  5. Retrospective theme synthesis (from raw feedback)

Everything runs locally on your laptop through Ollama — no API key, no
internet calls, no per-use billing.

Usage (from PyCharm terminal or any terminal):
    python pm_assistant.py

Requires:
    1. Ollama installed and running: https://ollama.com/download
    2. The Llama 3.3 model pulled locally:
           ollama pull llama3.3
    3. The Python client: pip install ollama

Note: Llama 3.3 is a large model (~40GB download, needs a good amount of
RAM to run smoothly). If your laptop struggles with it, consider
'ollama pull llama3.1' (8B version) instead and change MODEL below.
"""

import sys
import ollama

MODEL = "llama3.1"  # change to "llama3.1" or another pulled model if needed


def get_client():
    # Confirm Ollama is running and the model is available before proceeding.
    try:
        models = ollama.list().get("models", [])
        available = [m.get("model", "") for m in models]
        if not any(MODEL in name for name in available):
            print(f"\n[ERROR] Model '{MODEL}' not found in Ollama.")
            print(f"Pull it first by running:  ollama pull {MODEL}\n")
            sys.exit(1)
    except Exception:
        print("\n[ERROR] Could not connect to Ollama. Is it installed and running?")
        print("Download it at https://ollama.com/download, then run 'ollama serve' "
              "(or just open the Ollama app) before trying again.\n")
        sys.exit(1)
    return ollama


def call_llm(client, system_prompt, user_content, max_tokens=1500):
    response = client.chat(
        model=MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_content},
        ],
        options={"num_predict": max_tokens},
    )
    return response["message"]["content"]


def read_multiline_input(prompt_label):
    print(f"\n{prompt_label}")
    print("(Paste your text below. Type END on its own line when finished.)\n")
    lines = []
    while True:
        line = input()
        if line.strip() == "END":
            break
        lines.append(line)
    return "\n".join(lines)


def save_output(text, default_filename):
    save = input(f"\nSave output to a file? (y/n): ").strip().lower()
    if save == "y":
        filename = input(f"Filename [{default_filename}]: ").strip() or default_filename
        with open(filename, "w", encoding="utf-8") as f:
            f.write(text)
        print(f"Saved to {filename}")


# ---------------------------------------------------------------------------
# 1. Meeting Minutes Generator
# ---------------------------------------------------------------------------
def generate_meeting_minutes(client):
    raw_notes = read_multiline_input("Paste your raw meeting notes:")
    system_prompt = (
        "You are an experienced project management assistant. Convert raw, messy "
        "meeting notes into structured, professional meeting minutes. Always include "
        "three sections: 'Decisions Made', 'Action Items' (as a table with Owner and "
        "Due Date columns, inferring reasonable placeholders like 'TBD' if missing), "
        "and 'Open Issues'. Be concise and business-appropriate."
    )
    output = call_llm(client, system_prompt, raw_notes)
    print("\n----- MEETING MINUTES -----\n")
    print(output)
    save_output(output, "meeting_minutes.md")


# ---------------------------------------------------------------------------
# 2. Status Report Summarizer
# ---------------------------------------------------------------------------
def generate_status_summary(client):
    raw_data = read_multiline_input(
        "Paste your raw status data (task list, % complete, notes, etc.):"
    )
    system_prompt = (
        "You are an experienced project management assistant. Summarize raw project "
        "status data into a concise 3-paragraph executive summary covering: overall "
        "project health (with a status color: Green/Amber/Red and why), key risks or "
        "blockers, and what decisions or support are needed from leadership. Write in "
        "a professional, direct tone suitable for a steering committee."
    )
    output = call_llm(client, system_prompt, raw_data)
    print("\n----- EXECUTIVE STATUS SUMMARY -----\n")
    print(output)
    save_output(output, "status_summary.md")


# ---------------------------------------------------------------------------
# 3. Risk Register Generator
# ---------------------------------------------------------------------------
def generate_risk_register(client):
    project_desc = read_multiline_input(
        "Describe your project (type, industry, scope, duration, team size):"
    )
    system_prompt = (
        "You are an experienced project management assistant specializing in risk "
        "management. Given a project description, generate a risk register with at "
        "least 12 risks. Format as a markdown table with columns: ID, Risk Description, "
        "Category (Technical/Organizational/Data/Vendor/Schedule), Likelihood "
        "(Low/Medium/High), Impact (Low/Medium/High), and Suggested Mitigation."
    )
    output = call_llm(client, system_prompt, project_desc, max_tokens=2500)
    print("\n----- RISK REGISTER -----\n")
    print(output)
    save_output(output, "risk_register.md")


# ---------------------------------------------------------------------------
# 4. Stakeholder Message Rewriter
# ---------------------------------------------------------------------------
def rewrite_for_stakeholders(client):
    original_msg = read_multiline_input("Paste the original update/message:")
    print("\nWho are the target audiences? (comma-separated, e.g.: dev team, exec sponsor, client)")
    audiences = input("> ").strip()
    system_prompt = (
        "You are an experienced project management communications assistant. Take the "
        "given project update and rewrite it separately for each requested audience, "
        "adjusting tone, length, and level of technical detail appropriately. Clearly "
        "label each version with a heading."
    )
    user_content = f"Original update:\n{original_msg}\n\nRewrite this for the following audiences: {audiences}"
    output = call_llm(client, system_prompt, user_content, max_tokens=2000)
    print("\n----- STAKEHOLDER VERSIONS -----\n")
    print(output)
    save_output(output, "stakeholder_messages.md")


# ---------------------------------------------------------------------------
# 5. Retrospective Theme Synthesizer
# ---------------------------------------------------------------------------
def synthesize_retro(client):
    raw_feedback = read_multiline_input(
        "Paste raw retrospective feedback (one item per line, from any number of team members):"
    )
    system_prompt = (
        "You are an experienced agile coach and project management assistant. Analyze "
        "raw retrospective feedback and identify 3-5 recurring themes. For each theme, "
        "include 1-2 supporting quotes from the feedback and one concrete, actionable "
        "process improvement suggestion for the next project phase."
    )
    output = call_llm(client, system_prompt, raw_feedback, max_tokens=2000)
    print("\n----- RETROSPECTIVE THEMES -----\n")
    print(output)
    save_output(output, "retro_themes.md")


# ---------------------------------------------------------------------------
# Main Menu
# ---------------------------------------------------------------------------
def main():
    client = get_client()

    menu = {
        "1": ("Generate Meeting Minutes", generate_meeting_minutes),
        "2": ("Generate Status Report Summary", generate_status_summary),
        "3": ("Generate Risk Register", generate_risk_register),
        "4": ("Rewrite Update for Multiple Stakeholders", rewrite_for_stakeholders),
        "5": ("Synthesize Retrospective Feedback", synthesize_retro),
        "6": ("Exit", None),
    }

    while True:
        print("\n" + "=" * 50)
        print("GEN AI PM ASSISTANT (Local Llama 3.3)")
        print("=" * 50)
        for key, (label, _) in menu.items():
            print(f"  {key}. {label}")
        choice = input("\nSelect an option: ").strip()

        if choice == "6":
            print("Goodbye!")
            break
        elif choice in menu:
            _, func = menu[choice]
            try:
                func(client)
            except Exception as e:
                print(f"\n[ERROR] Something went wrong: {e}\n")
        else:
            print("Invalid option, try again.")


if __name__ == "__main__":
    main()
