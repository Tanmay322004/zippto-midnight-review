"""Same interactive dashboard, embedded in a Streamlit application."""
from pathlib import Path
import streamlit as st

st.set_page_config(page_title='Zippto | Midnight delivery',layout='wide',initial_sidebar_state='collapsed')
root=Path(__file__).resolve().parent/'docs'
page=(root/'index.html').read_text(encoding='utf8')
# Relative file links inside a Streamlit iframe otherwise point to the component host.
base='https://zippto-midnight-review-26.growingcairn512.chatgpt.site/'
for name in ('notebooks/index.html','Zippto_Report.pdf','Zippto_CFO_Memo.pdf','answers.csv','queries.sql'):
    page=page.replace(f'href="{name}"',f'href="{base}{name}"')
st.iframe(page, height="content", alt="Zippto dashboard")
with st.expander('Download local copies of the report, CFO memo and all 12 queries'):
    for name in ('Zippto_Report.pdf','Zippto_CFO_Memo.pdf','answers.csv','queries.sql'):
        st.download_button(name,(root/name).read_bytes(),file_name=name,key=name)
