# Simplest Agent with Output Type

This project demonstrates how to use structured outputs with OpenAI Agents SDK using Pydantic models.

## Documentation
https://openai.github.io/openai-agents-python/

## Scripts

### script1.py - Movie Review
Demonstrates structured output for movie reviews with ratings, genre, summary, and recommendations.

**Run:**
```bash
python script1.py
```

**Output Schema:**
- title (str)
- rating (int, 1-10)
- genre (str)
- summary (str)
- recommendation (bool)

### script2.py - Person Information Extraction
Extracts structured information about people from natural language queries.

**Run:**
```bash
python script2.py
```

**Output Schema:**
- name (str)
- age (int)
- occupation (str)
- country (str)

### script3.py - Math Problem Solver
Solves math problems with step-by-step reasoning in a structured format.

**Run:**
```bash
python script3.py
```

**Output Schema:**
- problem (str)
- solution (int)
- steps (list[str])
- difficulty (str)

## Setup

```bash
# Activate virtual environment
source .venv/bin/activate

# Set your OpenAI API key
export OPENAI_API_KEY="your-api-key-here"

# Run any script
python script1.py
python script2.py
python script3.py
```

## Key Benefits

✓ **Type-safe responses** - Pydantic models ensure data integrity
✓ **Easy to parse** - No manual JSON parsing required
✓ **Guaranteed schema** - Output always matches your defined structure
✓ **Better integration** - Works seamlessly with downstream systems
✓ **Automatic validation** - Pydantic validates all fields automatically
