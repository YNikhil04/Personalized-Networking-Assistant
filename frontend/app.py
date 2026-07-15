import streamlit as st
import requests

BACKEND_URL = "http://localhost:8000"

st.set_page_config(
    page_title="Personalized Networking Assistant",
    page_icon="🤝",
    layout="wide"
)

st.title("🤝 Personalized Networking Assistant")
st.subheader("Generate tailor-made conversation starters for networking events")

# Create Two Columns: Primary Generator and Historical Log / Fact Checker
col1, col2 = st.columns([3, 2])

with col1:
    st.markdown("### 🚀 Step 1: Tell us about the Event")
    event_desc = st.text_area(
        "Event Description", 
        placeholder="Enter details of your event (e.g., 'Annual Tech Summit covering Generative AI, cloud scaling, and venture funding dynamics in 2026...')"
    )
    
    user_interests = st.text_input(
        "Your Interests / Expertise", 
        placeholder="e.g., distributed databases, angel investing, vector search"
    )

    if st.button("Generate Tailored Icebreakers", type="primary"):
        if not event_desc or len(event_desc.strip()) < 10:
            st.warning("Please provide a more descriptive event overview (at least 10 characters).")
        elif not user_interests:
            st.warning("Please enter at least one professional interest.")
        else:
            with st.spinner("Analyzing parameters and generating icebreakers..."):
                try:
                    interests_list = [i.strip() for i in user_interests.split(",") if i.strip()]
                    response = requests.post(
                        f"{BACKEND_URL}/generate-conversation",
                        json={"description": event_desc, "interests": interests_list}
                    )
                    
                    if response.status_code == 200:
                        data = response.json()
                        st.session_state["session_id"] = data["session_id"]
                        st.session_state["prompts"] = data["prompts"]
                        st.session_state["detected_themes"] = data["themes"]
                        st.success("Successfully generated customized prompts!")
                    else:
                        st.error(f"Backend API returned an error: {response.text}")
                except requests.exceptions.ConnectionError:
                    st.error("Cannot reach the FastAPI backend server. Make sure it is running on http://localhost:8000")

    # Render Active Generative Output & Feedback Controls
    if "prompts" in st.session_state:
        st.write("---")
        st.markdown(f"**Identified Event Themes:** `{' | '.join(st.session_state['detected_themes'])}`")
        st.markdown("### 💬 Your Customized Conversation Starters")
        
        for idx, prompt in enumerate(st.session_state["prompts"]):
            with st.container():
                st.info(f"**Option {idx+1}:** \"{prompt}\"")
                
                # Feedback elements inline
                fb_col1, fb_col2, _ = st.columns([1, 1, 8])
                with fb_col1:
                    if st.button("👍 Good", key=f"up_{idx}"):
                        requests.post(
                            f"{BACKEND_URL}/feedback",
                            json={
                                "session_id": st.session_state["session_id"],
                                "prompt_selected": prompt,
                                "is_positive": True
                            }
                        )
                        st.toast("Thanks for your positive feedback!")
                with fb_col2:
                    if st.button("👎 Poor", key=f"down_{idx}"):
                        requests.post(
                            f"{BACKEND_URL}/feedback",
                            json={
                                "session_id": st.session_state["session_id"],
                                "prompt_selected": prompt,
                                "is_positive": False
                            }
                        )
                        st.toast("Feedback recorded to improve our templates.")

with col2:
    st.markdown("### 🔍 Wikipedia Fact Verification")
    fact_input = st.text_input("Unfamiliar event topic? Look it up:", placeholder="e.g., WebAssembly, Generative AI")
    if st.button("Query Fact Checker"):
        if fact_input:
            with st.spinner("Querying Wikipedia API..."):
                try:
                    res = requests.post(f"{BACKEND_URL}/fact-check", json={"term": fact_input})
                    if res.status_code == 200:
                        body = res.json()
                        if body["verified"]:
                            st.success("Factual Match Found:")
                            st.write(body["summary"])
                            st.caption(f"[Read full article on Wikipedia]({body['url']})")
                        else:
                            st.warning(body["summary"])
                except Exception as e:
                    st.error(f"Could not connect: {e}")
        else:
            st.warning("Enter a term to query.")

    st.markdown("---")
    st.markdown("### 📜 Session History")
    if st.button("Refresh Feed History"):
        try:
            h_res = requests.get(f"{BACKEND_URL}/history")
            if h_res.status_code == 200:
                history_data = h_res.json()
                if not history_data:
                    st.info("No saved histories found yet.")
                for item in reversed(history_data[-5:]): # Last 5 records
                    with st.expander(f"Event: {item['event_description'][:40]}..."):
                        st.markdown(f"**Interests:** {', '.join(item['interests'])}")
                        st.markdown(f"**Themes:** {', '.join(item['themes'])}")
                        st.markdown("**Generated Outputs:**")
                        for p in item["prompts"]:
                            st.markdown(f"- *{p}*")
            else:
                st.error("Error retrieving logs.")
        except Exception as e:
            st.error(f"Could not connect to history log: {e}")