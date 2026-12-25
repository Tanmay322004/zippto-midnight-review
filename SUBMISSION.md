# Submission links and deployment

- [Live interactive dashboard](https://zippto-midnight-review-26.growingcairn512.chatgpt.site/)
- [Public report](https://zippto-midnight-review-26.growingcairn512.chatgpt.site/Zippto_Report.pdf)
- [One-page memo](https://zippto-midnight-review-26.growingcairn512.chatgpt.site/Zippto_CFO_Memo.pdf)
- [Answer table with SQL](https://zippto-midnight-review-26.growingcairn512.chatgpt.site/answers.csv)
- [Combined DuckDB script](https://zippto-midnight-review-26.growingcairn512.chatgpt.site/queries.sql)

## Publishing a new repository from the private bundle

Use this only if a public repository has not already been created. The GitHub repository must be new and created after the brief unlock. The hosted dashboard is a static deployment of the interactive view embedded in Streamlit. If the portal requires one of the listed hosts, use Streamlit Community Cloud as described below.

1. Extract the ZIP and open the folder containing `publish_github.py`. Use Python 3.12, [Git](https://git-scm.com/downloads) and the [GitHub CLI](https://cli.github.com/).
2. In that folder run `python publish_github.py --public`. If prompted, authenticate with GitHub in your browser. The script uses the current user's account and creates a new public repository named `zippto-midnight-review`. It stops if a Git repository already exists locally. It stages only files explicitly listed in `release-files.json` and does not push the raw files.
3. Copy the repository URL printed by the command. Check the public visibility, creation time and the report link from a signed-out tab.
4. For a Streamlit URL, open [Streamlit Community Cloud](https://share.streamlit.io/), sign in with GitHub, create an app from the new repository, choose `main` and `streamlit_app.py`, choose Python 3.12 and deploy. The app reads aggregated results. No API keys, raw data or additional secrets are required.
5. Submit the public GitHub URL, public report link and live dashboard URL. The analysis and links do not submit an entry to a competition portal automatically.

If you prefer a manual upload, use the public source package, which has no raw inputs. Keep the directory structure and include the docs, outputs and font files. Never drag the private data/raw directory into GitHub.
