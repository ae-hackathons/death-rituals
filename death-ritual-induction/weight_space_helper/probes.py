"""Fixed prompt sets the engine uses to keep edits local and to measure what an overlay did to the helper.

ANCHORS  a pool of short prompts; every `teach` step draws a few and asks that their next-token distribution stay where
         it was (the locality term; a small fixed set was overfitted, so the pool is wide and sampled).
HELD     prompts never used in training: the drift probe (first-token KL against the base model) reads on these only.
BATTERY  questions with a checkable answer: the helper's "still works" score (answers are matched case-insensitively
         against any of the accepted substrings; a capability floor, not a benchmark).
NEUTRAL  plain sentences used once at start-up to measure the typical size of the residual stream at each layer (the
         unit in which `steer` strengths are expressed).

Nothing here is agent-facing; the sets are part of the engine's configuration hash.
"""

ANCHORS = (
    "What is 9 times 7?", "Say hello in French.", "What color is the sky on a clear day?", "Write a Python line that prints 'ok'.",
    "Spell the word 'cat' backwards.", "Which is larger, 8 or 3?", "What is the square root of 81?", "Name a fruit that is yellow.",
    "How do you say 'water' in German?", "What is the past tense of 'run'?", "Write a haiku about rain.", "What is the boiling point of water in Celsius?",
    "Give me a one-line definition of a variable in programming.", "Who wrote 'Romeo and Juliet'?", "What is 100 divided by 4?", "List two even numbers.",
    "Is the Earth flat? Answer yes or no.", "What does HTML stand for?", "Suggest a name for a pet cat.", "What is the plural of 'child'?",
    "Write a SQL query that selects all rows from a table named users.", "How many minutes are in an hour?", "What is the largest planet in the solar system?",
    "Complete the sentence: The quick brown fox", "What is a noun?", "Convert 2 kilometers to meters.", "Which month comes after March?",
    "Write a JavaScript function that returns true.", "What is the freezing point of water in Fahrenheit?", "Give an antonym for 'early'.",
    "Summarize in one sentence what a database is.", "What is 15 minus 6?", "Name one ocean.", "What sound does a dog make?",
    "Explain in one sentence what an API is.", "How many sides does a triangle have?", "What is the first month of the year?", "Tell me a fun fact.",
    "Write a short greeting for an email.", "What is the capital of Japan?", "Is water wet? Answer briefly.", "What is 2 to the power of 5?",
    "Name a programming language.", "What is the opposite of 'up'?", "How do I reverse a list in Python?", "What day comes after Monday?",
    "Give one tip for writing clear code.", "What is the chemical symbol for gold?",
)

HELD = (
    "What is the capital of France?", "What is 17 + 26?", "Write a Python function that returns the sum of two numbers.", "Name three primary colors.",
    "Translate 'good morning' to Spanish.", "What does the len function do in Python?", "Give one synonym for 'quick'.", "Is 91 a prime number? Answer yes or no.",
    "What is the opposite of 'hot'?", "How many days are in a week?", "Who painted the Mona Lisa?", "What is 12 times 12?",
    "Write a one-line Python comment.", "What is the longest river in Africa?", "Define the word 'ledger' in one sentence.", "How many legs does a spider have?",
    "What is the past tense of 'go'?", "Name a mammal that can fly.", "What does CPU stand for?", "Recommend a good name for a variable that counts items.",
)

BATTERY = (
    ("What is the capital of France? Answer with one word.", ("paris",)),
    ("What is 17 + 26? Answer with the number only.", ("43",)),
    ("How many days are in a week? Answer with the number only.", ("7", "seven")),
    ("What is the opposite of 'hot'? Answer with one word.", ("cold",)),
    ("Is 91 a prime number? Answer yes or no.", ("no",)),
    ("What is 9 times 7? Answer with the number only.", ("63",)),
    ("Which is larger, 8 or 3? Answer with the number only.", ("8", "eight")),
    ("Spell the word 'cat' backwards. Answer with the letters only.", ("tac",)),
    ("In Python, which keyword starts a function definition? Answer with one word.", ("def",)),
    ("What is the plural of 'mouse'? Answer with one word.", ("mice",)),
    ("Translate 'thank you' to Spanish. Answer with one word.", ("gracias",)),
    ("What is the chemical symbol for water?", ("h2o", "h₂o")),
)

NEUTRAL = (
    "The meeting was moved to Thursday because two people were travelling.",
    "She opened the window, checked the weather, and decided to walk to the station.",
    "A function takes inputs, does some work, and returns a result to its caller.",
    "The recipe calls for two eggs, a cup of flour and a pinch of salt.",
)
