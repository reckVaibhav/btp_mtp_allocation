import streamlit as st
import pandas as pd
import numpy as np
import logging
import traceback
from io import BytesIO


# ---------------- Logger Setup ------------------
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


# ---------------- Allocation Logic ---------------
def allocate_students(df):
    try:
        logger.info("Starting allocation process...")

        # Detect CGPA column dynamically
        cgpa_col = None
        for col in df.columns:
            if 'cgpa' in col.lower():
                cgpa_col = col
                break

        if cgpa_col is None:
            raise ValueError("CGPA column not found")

        logger.info(f"Detected CGPA column: {cgpa_col}")

        # Identify faculty preference columns (after CGPA)
        pref_cols = list(df.columns[df.columns.get_loc(cgpa_col) + 1:])
        if len(pref_cols) == 0:
            raise ValueError("No faculty preference columns detected.")

        logger.info(f"Detected {len(pref_cols)} faculty columns: {pref_cols}")

        # Convert preference columns to numeric
        df[pref_cols] = df[pref_cols].apply(pd.to_numeric, errors='coerce')

        # Sort by CGPA (descending)
        df_sorted = df.sort_values(by=cgpa_col, ascending=False).reset_index(drop=True)

        # MOD-N allocation
        n = len(pref_cols)
        allocations = []
        alloc_ranks = []

        for i, row in df_sorted.iterrows():
            target_rank = (i % n) + 1
            assigned_fac = None

            for fac in pref_cols:
                if row[fac] == target_rank:
                    assigned_fac = fac
                    break

            allocations.append(assigned_fac)
            alloc_ranks.append(target_rank if assigned_fac else None)

        df_sorted["Allocated"] = allocations
        df_sorted["Alloc_rank"] = alloc_ranks

        logger.info("Allocation completed successfully")
        return df_sorted, pref_cols

    except Exception as e:
        logger.error(f"Error in allocation: {str(e)}")
        logger.error(traceback.format_exc())
        raise


# ------- Faculty preference stats output ---------
def fac_preference_stats(df, pref_cols):
    try:
        logger.info("Generating faculty preference stats...")

        stats = []
        unique_ranks = sorted(df["Alloc_rank"].dropna().unique())

        for fac in pref_cols:
            fac_data = {"Faculty": fac}

            for r in unique_ranks:
                fac_data[f"Rank_{int(r)}"] = int(len(df[(df["Allocated"] == fac) & (df["Alloc_rank"] == r)]))

            fac_data["Total"] = int(len(df[df["Allocated"] == fac]))
            stats.append(fac_data)

        return pd.DataFrame(stats)

    except Exception as e:
        logger.error(f"Error generating stats: {str(e)}")
        logger.error(traceback.format_exc())
        raise


# ---------------- Streamlit UI -------------------
st.title("BTP/MTP Allocation System 🧑‍🎓📊")

uploaded_file = st.file_uploader("Upload input CSV file", type=["csv"])

if st.button("Run Allocation"):
    if uploaded_file is None:
        st.error("Please upload a file first!")
    else:
        try:
            df = pd.read_csv(uploaded_file)
            st.success("File loaded successfully ✅")

            # Run allocation
            allocated_df, pref_cols = allocate_students(df)

            # Create stats
            stats_df = fac_preference_stats(allocated_df, pref_cols)

            st.subheader("Allocation Preview (Top 20)")
            st.dataframe(allocated_df.head(20))

            # Download buttons for output files
            alloc_buffer = BytesIO()
            allocated_df.to_csv(alloc_buffer, index=False)
            alloc_buffer.seek(0)

            stats_buffer = BytesIO()
            stats_df.to_csv(stats_buffer, index=False)
            stats_buffer.seek(0)

            st.download_button(
                label="Download Allocation CSV",
                data=alloc_buffer,
                file_name="output_btp_mtp_allocation.csv",
                mime="text/csv"
            )

            st.download_button(
                label="Download Faculty Preference Stats CSV",
                data=stats_buffer,
                file_name="fac_preference_count.csv",
                mime="text/csv"
            )

            st.success("Process complete ✅")

        except Exception as e:
            st.error(f"Error: {e}")
            st.text(traceback.format_exc())
            logger.error("Application crashed during allocation")
            logger.error(traceback.format_exc())
