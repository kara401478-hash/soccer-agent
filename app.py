import streamlit as st
from groq import Groq
from ddgs import DDGS

client = Groq(api_key=st.secrets["GROQ_API_KEY"])

def search_web(query: str) -> str:
    with DDGS() as ddgs:
        results = list(ddgs.text(query, max_results=5, region="wt-wt"))
    if not results:
        return "検索結果が見つかりませんでした。"
    return "\n".join([f"・{r['title']}: {r['body']}" for r in results])

def chat(messages: list) -> str:
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=messages,
    )
    return response.choices[0].message.content

SYSTEM_PROMPT = """あなたはプレミアリーグとラリーガの専門アシスタントです。
【絶対ルール】検索結果が提供された場合、その内容だけを根拠に答えてください。
自分の学習データは一切使わず、検索結果に書いてあることだけを日本語で答えてください。
検索結果に情報がなければ「検索結果から確認できませんでした」と答えてください。"""

st.title("⚽ サッカーエージェント")
st.caption("プレミアリーグ・ラリーガ情報をなんでも聞いてね")

if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

if prompt := st.chat_input("例：ハーランドの今期得点数は？"):
    needs_search = True

    search_result = ""
    if needs_search:
        with st.spinner("検索中..."):
            search_result = search_web(f"{prompt} soccer 2025-26 season")
        # st.info(f"🔍 検索結果:\n{search_result}")  # デバッグ表示

    user_content = prompt
    if search_result:
        user_content = f"質問：{prompt}\n\n【検索結果】\n{search_result}\n\n上記の検索結果のみを使って日本語で答えてください。"

    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.write(prompt)

    with st.chat_message("assistant"):
        with st.spinner("考え中..."):
            full_messages = [{"role": "system", "content": SYSTEM_PROMPT}] + \
                [{"role": "user", "content": user_content}]
            response = chat(full_messages)
        st.write(response)

    st.session_state.messages.append({"role": "assistant", "content": response})