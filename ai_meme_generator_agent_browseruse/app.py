import asyncio
import os
import re
import traceback
from typing import Optional

import streamlit as st
from browser_use import Agent
from dotenv import load_dotenv
from langchain_anthropic import ChatAnthropic
from langchain_openai import ChatOpenAI

load_dotenv()

MODEL_CONFIG = {
    "Claude": {
        "env_var": "ANTHROPIC_API_KEY",
        "help": "Get your API key from https://console.anthropic.com",
    },
    "DeepSeek": {
        "env_var": "DEEPSEEK_API_KEY",
        "help": "Get your API key from https://platform.deepseek.com",
    },
    "OpenAI": {
        "env_var": "OPENAI_API_KEY",
        "help": "Get your API key from https://platform.openai.com",
    },
}


def build_llm(model_choice: str, api_key: str):
    if model_choice == "Claude":
        return ChatAnthropic(
            model="claude-3-5-sonnet-20241022",
            api_key=api_key,
        )

    if model_choice == "DeepSeek":
        return ChatOpenAI(
            base_url="https://api.deepseek.com/v1",
            model="deepseek-chat",
            api_key=api_key,
            temperature=0.3,
        )

    return ChatOpenAI(
        model="gpt-4o",
        api_key=api_key,
        temperature=0.0,
    )


def extract_imgflip_image_url(agent_result: Optional[str]) -> Optional[str]:
    if not agent_result:
        return None

    direct_match = re.search(r"https://i\.imgflip\.com/([A-Za-z0-9]+)\.(?:jpg|jpeg|png)", agent_result)
    if direct_match:
        return direct_match.group(0)

    page_match = re.search(r"https://imgflip\.com/i/([A-Za-z0-9]+)", agent_result)
    if page_match:
        meme_id = page_match.group(1)
        return f"https://i.imgflip.com/{meme_id}.jpg"

    return None


def build_task_description(query: str) -> str:
    return (
        "You are a meme generator expert. You are given a query and you need to generate a meme for it.\n"
        "1. Go to https://imgflip.com/memetemplates \n"
        "2. Click on the Search bar in the middle and search for ONLY ONE MAIN ACTION VERB "
        f"(like 'bully', 'laugh', 'cry') in this query: '{query}'\n"
        f"3. Choose any meme template that metaphorically fits the meme topic: '{query}'\n"
        "   by clicking on the 'Add Caption' button below it\n"
        f"4. Write a Top Text (setup/context) and Bottom Text (punchline/outcome) related to '{query}'.\n"
        "5. Check the preview making sure it is funny and a meaningful meme. Adjust text directly if needed. \n"
        "6. Look at the meme and text on it, if it does not make sense, retry with different text. \n"
        "7. Click on the Generate meme button to generate the meme\n"
        "8. Copy the image link and give it as the output\n"
    )


async def generate_meme(query: str, model_choice: str, api_key: str) -> Optional[str]:
    llm = build_llm(model_choice, api_key)
    agent = Agent(
        task=build_task_description(query),
        llm=llm,
        max_actions_per_step=5,
        max_failures=25,
        use_vision=(model_choice != "DeepSeek"),
    )

    history = await agent.run()
    return extract_imgflip_image_url(history.final_result())


def get_default_api_key(model_choice: str) -> str:
    env_var = MODEL_CONFIG[model_choice]["env_var"]
    return os.getenv(env_var, "")


def render_sidebar() -> tuple[str, str]:
    with st.sidebar:
        st.header("Model Configuration")
        model_choice = st.selectbox(
            "Select AI Model",
            ["Claude", "DeepSeek", "OpenAI"],
            index=0,
            help="Choose which LLM to use for meme generation.",
        )

        manual_api_key = st.text_input(
            f"{model_choice} API Key",
            type="password",
            help=MODEL_CONFIG[model_choice]["help"],
        )
        st.caption("The app can use API keys from .env without displaying them here.")

    return model_choice, manual_api_key or get_default_api_key(model_choice)


def main() -> None:
    st.set_page_config(
        page_title="AI Meme Generator Agent",
        page_icon="AI",
        layout="centered",
    )

    st.title("AI Meme Generator Agent - Browser Use")
    st.info(
        "This app uses an AI browser agent to generate memes on ImgFlip. "
        "Provide an API key, describe the meme idea, and let the browser automation do the rest."
    )

    model_choice, api_key = render_sidebar()

    st.subheader("Describe Your Meme Concept")
    query = st.text_input(
        "Meme Idea Input",
        placeholder="Example: AI agents debugging their own browser automation",
        label_visibility="collapsed",
    )

    if st.button("Generate Meme", type="primary"):
        if not api_key:
            st.warning(f"Please provide the {model_choice} API key.")
            st.stop()

        if not query:
            st.warning("Please enter a meme idea.")
            st.stop()

        with st.spinner(f"{model_choice} is generating your meme..."):
            try:
                meme_url = asyncio.run(generate_meme(query, model_choice, api_key))
            except Exception:
                traceback.print_exc()
                st.error("Generation failed. Check your API key, model access, network, and Playwright setup.")
                st.caption("For local debugging, check the terminal logs for the full error.")
                st.stop()

        if meme_url:
            st.success("Meme generated successfully.")
            st.image(meme_url, caption="Generated Meme Preview", use_container_width=True)
            st.markdown(f"**Direct image URL:** [{meme_url}]({meme_url})")
        else:
            st.error("The agent finished, but no ImgFlip image URL was found. Try a different prompt.")


if __name__ == "__main__":
    main()
