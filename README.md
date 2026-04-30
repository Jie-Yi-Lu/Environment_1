# Data Analysis Project

A structured data analysis project with separation of concerns for data loading, cleaning, exploration, and reporting.

## How to Run

1. **Set up the environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. **Explore the data:**
   Open `notebooks/01_explore.ipynb` in Jupyter and run the cells to explore your dataset.

3. **Customize the pipeline:**
   - Add raw data to `data/raw/`
   - Modify `src/load_data.py` to load your data
   - Modify `src/clean_data.py` to clean your data
   - Add more notebooks or scripts as needed

4. **Generate outputs:**
   Save processed data to `data/processed/` and reports to `reports/`
