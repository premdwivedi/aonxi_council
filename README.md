# Aonxi Language Model Council

The "Brain" of the Revenue Operating System.

## Project Structure
- `council/`: Core logic (Agents, Judges, Arbiter, Memory).
- `data/`: Tenant memory data.
- `output/`: Audit logs.
- `main.py`: Entry point.

## Setup & Run

1. **Environment**:
   The project includes a virtual environment. Activate it:
   - Windows: `venv\Scripts\activate`
   - Linux/Mac: `source venv/bin/activate`

2. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Run**:
   ```bash
   python main.py
   ```

## Note
Ensure `GOOGLE_API_KEY` is set in your environment variables or in a `.env` file.
