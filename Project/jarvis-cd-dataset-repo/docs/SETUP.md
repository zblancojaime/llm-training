# SETUP.md

# Project Setup Instructions

## Prerequisites

Before you begin, ensure you have the following installed:

- Python 3.6 or higher
- pip (Python package installer)

## Environment Setup

1. **Clone the Repository**

   Open your terminal and run the following command to clone the repository:

   ```
   git clone https://github.com/yourusername/jarvis-cd-dataset-repo.git
   ```

   Navigate into the project directory:

   ```
   cd jarvis-cd-dataset-repo
   ```

2. **Create a Virtual Environment**

   It is recommended to create a virtual environment to manage dependencies. You can create one using the following command:

   ```
   python -m venv venv
   ```

   Activate the virtual environment:

   - On Windows:
     ```
     venv\Scripts\activate
     ```

   - On macOS/Linux:
     ```
     source venv/bin/activate
     ```

3. **Install Dependencies**

   Install the required packages using pip:

   ```
   pip install -r requirements.txt
   ```

## Running the Project

After setting up the environment and installing dependencies, you can run the scripts located in the `scripts` directory. For example, to process the data, you can execute:

```
python scripts/data_processing.py
```

## Additional Notes

- Ensure that the `data/dataset.json` file is present in the `data` directory before running the scripts.
- Refer to the `docs/README.md` for more information on usage and examples.