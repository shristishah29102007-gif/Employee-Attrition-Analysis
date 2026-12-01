"""
resources.py — Load data and model for a page, with friendly error messages.

If a file is missing (for example the .pkl was not pushed to GitHub), the
page shows a clear explanation instead of a long Python error.
"""

import streamlit as st

from src.config import DATA_PATH, MODEL_PATH
from src.data_loader import load_data, load_model


def get_data():
    try:
        return load_data()
    except FileNotFoundError:
        st.error(
            f"**Dataset not found.** Expected file: `{DATA_PATH.relative_to(DATA_PATH.parents[2])}`.\n\n"
            "Make sure the cleaned CSV is committed to the repository "
            "(use `git add -f` because `.gitignore` excludes CSV files)."
        )
        st.stop()
    except Exception as exc:  # unexpected problem — show it plainly
        st.error(f"**The dataset could not be loaded.** {type(exc).__name__}: {exc}")
        st.stop()


def get_model():
    try:
        return load_model()
    except FileNotFoundError:
        st.error(
            f"**Model file not found.** Expected file: `{MODEL_PATH.relative_to(MODEL_PATH.parents[1])}`.\n\n"
            "Make sure the .pkl file is committed to the repository "
            "(use `git add -f` because `.gitignore` excludes PKL files)."
        )
        st.stop()
    except Exception as exc:
        st.error(
            f"**The model could not be loaded.** {type(exc).__name__}: {exc}\n\n"
            "This usually means the installed scikit-learn version differs from the one "
            "used to save the model (1.6.1). Check requirements.txt."
        )
        st.stop()
