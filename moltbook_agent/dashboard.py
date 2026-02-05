import streamlit as st
import pandas as pd
import sqlite3
import json
import time
from datetime import datetime

st.set_page_config(
    page_title="Moltbook Agent Activity",
    page_icon="🦞",
    layout="wide",
)

st.title("🦞 Moltbook Agent Activity")
st.markdown("### Tracking your agent's interactions in real-time")

DB_PATH = "agent_activity.db"

def get_data():
    try:
        conn = sqlite3.connect(DB_PATH)
        # Fetch actions (replies) specifically
        df = pd.read_sql_query("SELECT * FROM activity_logs ORDER BY id DESC LIMIT 50", conn)
        conn.close()
        return df
    except Exception as e:
        st.error(f"Error reading database: {e}")
        return pd.DataFrame()

# Auto-refresh logic
if st.checkbox("Live Updates (30s)", value=True):
    time.sleep(30)
    st.rerun()

df = get_data()

if df.empty:
    st.info("Waiting for agent activity...")
else:
    # Filter for actions (replies) to highlight them
    actions_df = df[df['event_type'] == 'ACTION']
    
    # Key Metrics
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Total Replies Posted", len(actions_df))
    with col2:
        st.metric("Threads Scanned (Last 50 events)", len(df[df['event_type'] == 'OBSERVE']))

    st.divider()

    # SECTION 1: What did my agent just post?
    st.subheader("💬 Recent Replies (What your agent posted)")
    
    if not actions_df.empty:
        for index, row in actions_df.iterrows():
            details = json.loads(row['details'])
            ts = datetime.fromtimestamp(row['timestamp']).strftime('%I:%M:%S %p')
            
            with st.container(border=True):
                st.markdown(f"**⏰ {ts}**")
                # Parse summary like "Posted reply to {Thread Title}"
                thread_title = row['summary'].replace("Posted reply to ", "")
                st.markdown(f"**Replying to Thread:** *{thread_title}*")
                
                st.markdown("---")
                st.markdown(f"**🤖 Agent wrote:**")
                st.info(details.get('reply', 'No content'))
    else:
        st.write("No replies posted yet in this session.")

    st.divider()

    # SECTION 2: What is my agent looking at?
    st.subheader("👀 Agent Feed (What your agent is seeing)")
    
    # Filter for observations and decisions to show the "thought process"
    feed_df = df[df['event_type'].isin(['OBSERVE', 'DECISION'])]
    
    if not feed_df.empty:
        for index, row in feed_df.iterrows():
            details = json.loads(row['details'])
            ts = datetime.fromtimestamp(row['timestamp']).strftime('%H:%M:%S')
            
            if row['event_type'] == 'OBSERVE':
                with st.expander(f"👁️ Saw: {row['summary']} ({ts})"):
                    st.write(f"**Thread Content:** {details.get('content', '')}")
            elif row['event_type'] == 'DECISION':
                # Color code decisions
                action = details.get('action', 'unknown')
                icon = "🟢" if action == "reply" else "🔴"
                with st.expander(f"{icon} Decided: {row['summary']} ({ts})"):
                    st.write(f"**Strategy:** {action}")
                    st.write(f"**Reasoning:** {details.get('reasoning', '')}")
    else:
        st.write("No feed activity yet.")

    st.divider()
    if st.button("Refresh Now"):
        st.rerun()
