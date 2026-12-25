import ast
import operator
import re

OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}

LESSONS = {
    "photosynthesis": {
        "title": "Photosynthesis",
        "answer": "Photosynthesis is how green plants turn light energy into chemical energy stored in glucose.",
        "points": [
            "The word equation is: carbon dioxide + water + light → glucose + oxygen.",
            "Chlorophyll in the chloroplast absorbs light. That energy splits water and drives sugar-making.",
            "The light reactions capture energy. The Calvin cycle uses that energy to build glucose.",
            "Oxygen is released as a by-product when water is split.",
        ],
        "example": "A leaf in sunlight takes in CO2 through stomata, uses water from the roots, and stores glucose. At night the plant uses that glucose in respiration.",
        "mistake": "Plants do not 'eat' sunlight. Light supplies energy; the atoms in glucose come from carbon dioxide and water.",
    },
    "newton": {
        "title": "Newton's laws of motion",
        "answer": "Newton's three laws describe how forces change the motion of objects.",
        "points": [
            "First law: an object keeps its velocity unless a net force acts on it (inertia).",
            "Second law: F = ma. A larger net force, or a smaller mass, produces a larger acceleration.",
            "Third law: forces come in pairs. If A pushes B, B pushes A with equal size and opposite direction.",
            "The paired forces act on different objects, so they do not cancel on one object.",
        ],
        "example": "A 2 kg book needs a net force of 6 N to accelerate at 3 m/s², because F = 2 × 3.",
        "mistake": "A moving object does not need a continuous force to keep constant velocity if friction is zero.",
    },
    "python": {
        "title": "Python",
        "answer": "Python is a readable programming language used for automation, data, web apps, and AI.",
        "points": [
            "Indentation defines blocks. A function body sits under def and is indented.",
            "Variables do not need a type declaration. A name can later refer to a different type.",
            "Lists are ordered and changeable. Tuples are ordered and fixed. Dicts map keys to values.",
            "A for loop walks a sequence. A while loop repeats while a condition stays true.",
        ],
        "example": "def greet(name):\n    return f'Hello, {name}'\n\nprint(greet('Asha'))",
        "mistake": "Mixing tabs and spaces, or forgetting the colon after def, if, and for, causes an IndentationError or SyntaxError.",
    },
    "react": {
        "title": "React",
        "answer": "React builds a user interface from components whose screen output is driven by state.",
        "points": [
            "A component is a function that returns JSX, which looks like HTML inside JavaScript.",
            "useState keeps a value that, when changed, asks React to render again.",
            "Props are inputs passed from a parent. State is data the component owns.",
            "Event handlers such as onClick update state. You do not edit the DOM by hand.",
        ],
        "example": "function Counter() {\n  const [count, setCount] = useState(0);\n  return <button onClick={() => setCount(count + 1)}>{count}</button>;\n}",
        "mistake": "Calling setCount(count + 1) twice in one click still uses the same old count unless you use the function form setCount(c => c + 1).",
    },
    "javascript": {
        "title": "JavaScript",
        "answer": "JavaScript runs in the browser and on servers. It handles logic, events, and data.",
        "points": [
            "let and const create block-scoped variables. const cannot be reassigned.",
            "Functions can be declarations or expressions, including arrow functions.",
            "Arrays and objects are the everyday data structures. JSON is their text form.",
            "Promises and async/await wait for work such as a network request.",
        ],
        "example": "const total = [2, 5, 7].reduce((sum, n) => sum + n, 0); // 14",
        "mistake": "== can coerce types. Prefer === so 0 === '0' stays false.",
    },
    "sql": {
        "title": "SQL",
        "answer": "SQL is the language used to query and change data in a relational database.",
        "points": [
            "SELECT chooses columns, FROM names the table, WHERE filters rows.",
            "INSERT adds rows, UPDATE changes them, DELETE removes them.",
            "JOIN combines tables using a shared key, usually a primary key and a foreign key.",
            "GROUP BY plus COUNT, SUM, or AVG summarizes many rows into one result per group.",
        ],
        "example": "SELECT course, COUNT(*) AS students\nFROM enrollments\nWHERE year = 2026\nGROUP BY course;",
        "mistake": "An UPDATE or DELETE without WHERE changes every row in the table.",
    },
    "database": {
        "title": "Databases",
        "answer": "A database stores related data so it can be found, updated, and kept consistent.",
        "points": [
            "A table is a set of rows. Each column has one kind of value.",
            "A primary key uniquely identifies a row. A foreign key points at a row in another table.",
            "Normalization reduces repeated data by splitting it into related tables.",
            "A transaction groups changes so they all succeed or all roll back.",
        ],
        "example": "A students table holds id, name, and email. A notes table stores student_id so each note belongs to one student.",
        "mistake": "Storing a whole list of subjects inside one text cell makes searching and updating unreliable. Use another table instead.",
    },
    "normalization": {
        "title": "Database normalization",
        "answer": "Normalization organizes tables so each fact is stored once and rows stay consistent.",
        "points": [
            "1NF: each cell holds one value, and each row can be identified.",
            "2NF: every non-key column depends on the whole primary key, not part of it.",
            "3NF: non-key columns depend on the key, not on each other.",
            "The goal is fewer update anomalies, not the maximum number of tables.",
        ],
        "example": "If student address is repeated on every enrollment row, move address to the students table and keep only student_id on enrollments.",
        "mistake": "Splitting tables without a key to join them back loses the relationship between the facts.",
    },
    "recursion": {
        "title": "Recursion",
        "answer": "Recursion is a function calling itself on a smaller input until it reaches a base case.",
        "points": [
            "Every recursive function needs a base case that stops the calls.",
            "Each call must move toward that base case.",
            "The call stack remembers where to continue after a recursive call returns.",
            "A loop can replace recursion when the problem is a simple repetition.",
        ],
        "example": "def factorial(n):\n    if n <= 1:\n        return 1\n    return n * factorial(n - 1)",
        "mistake": "Missing the base case, or calling factorial(n + 1), never stops and overflows the stack.",
    },
    "oop": {
        "title": "Object-oriented programming",
        "answer": "OOP groups data and the functions that use that data into objects created from classes.",
        "points": [
            "A class is the template. An object is one instance of that class.",
            "Encapsulation keeps internal details behind methods.",
            "Inheritance lets a child class reuse and extend a parent class.",
            "Polymorphism lets different classes respond to the same method name in their own way.",
        ],
        "example": "class Student:\n    def __init__(self, name):\n        self.name = name\n    def greet(self):\n        return f'Hi, I am {self.name}'",
        "mistake": "Inheritance is not required for every class. Use it when the child really is a kind of the parent.",
    },
    "machine learning": {
        "title": "Machine learning",
        "answer": "Machine learning finds patterns in examples so a program can make predictions on new data.",
        "points": [
            "Training data is the examples. A label is the answer you want predicted.",
            "A model is the learned rule. Training adjusts the model to reduce error.",
            "Testing data checks whether the model works on examples it did not train on.",
            "Overfitting means the model memorized the training set and fails on new data.",
        ],
        "example": "Emails marked spam or not spam can train a classifier. A new email is then scored as spam or not.",
        "mistake": "A high training score alone does not prove the model is useful. Check it on held-out data.",
    },
    "html": {
        "title": "HTML",
        "answer": "HTML describes the structure of a web page with elements such as headings, paragraphs, links, and forms.",
        "points": [
            "A tag usually has an opening and closing form, like <p> and </p>.",
            "Headings, lists, and sections tell the browser what each part is, not how it looks.",
            "Attributes such as href and src add information to a tag.",
            "CSS controls appearance. JavaScript controls behavior.",
        ],
        "example": "<a href='/notes'>My notes</a> is a link whose visible text is My notes.",
        "mistake": "Skipping heading levels or using a div for every piece of text makes the page harder to understand.",
    },
    "css": {
        "title": "CSS",
        "answer": "CSS selects HTML elements and sets how they look and how they are laid out.",
        "points": [
            "A rule has a selector and declarations, such as color and margin.",
            "Flexbox and grid arrange groups of elements.",
            "Specificity decides which rule wins when two rules target the same element.",
            "A class is reusable. An id should identify one element.",
        ],
        "example": ".card { display: flex; gap: 12px; border-radius: 12px; }",
        "mistake": "Setting a fixed pixel width on everything makes the page overflow on a phone. Prefer flexible layouts.",
    },
    "git": {
        "title": "Git",
        "answer": "Git records snapshots of a project so you can review, undo, and share changes.",
        "points": [
            "A commit is a saved snapshot with a message.",
            "A branch is a line of commits you can work on without changing main yet.",
            "git status shows what changed. git diff shows the actual edits.",
            "A remote is a copy on a server. push uploads commits. pull downloads them.",
        ],
        "example": "Edit a file, then git add the file, then git commit -m 'Explain recursion in the tutor'.",
        "mistake": "Committing secrets such as .env files publishes passwords. Keep those files ignored.",
    },
    "binary search": {
        "title": "Binary search",
        "answer": "Binary search finds a value in a sorted list by repeatedly cutting the search range in half.",
        "points": [
            "The list must be sorted first.",
            "Compare the target with the middle item.",
            "If the target is smaller, search the left half. If larger, search the right half.",
            "Each step throws away half of the remaining items, so it is much faster than checking every item.",
        ],
        "example": "In the sorted list 2, 5, 8, 11, 19, a search for 11 checks 8, then 11, and stops.",
        "mistake": "Using binary search on an unsorted list can skip the item you are looking for.",
    },
    "operating system": {
        "title": "Operating systems",
        "answer": "An operating system manages hardware and gives programs a way to run, store files, and share the computer.",
        "points": [
            "The process is a running program. The OS schedules which process uses the CPU.",
            "Memory management gives each process its own address space.",
            "The file system stores named data on disk.",
            "A system call is how a program asks the OS for a protected action, such as reading a file.",
        ],
        "example": "When you open a browser and a document together, the scheduler switches the CPU between them so both appear to run.",
        "mistake": "The OS does not run every program at the same instant on one CPU core. It switches quickly between them.",
    },
    "calculus": {
        "title": "Calculus",
        "answer": "Calculus studies change. Derivatives measure instantaneous rate of change, and integrals measure accumulated change.",
        "points": [
            "The derivative of position with respect to time is velocity.",
            "A positive derivative means the function is increasing at that point.",
            "The integral adds up many tiny pieces. The area under a curve is one meaning of that sum.",
            "The fundamental theorem connects derivatives and integrals as inverse ideas.",
        ],
        "example": "If distance is s(t) = t², then velocity is s'(t) = 2t. At t = 3, velocity is 6.",
        "mistake": "The derivative at a point is a number, the slope. The derivative function is the rule that gives that slope everywhere.",
    },
    "mitosis": {
        "title": "Mitosis",
        "answer": "Mitosis is cell division that produces two nuclei with the same chromosomes as the original cell.",
        "points": [
            "Interphase copies the DNA before division begins.",
            "Prophase, metaphase, anaphase, and telophase move and separate the chromosomes.",
            "Chromosomes line up in the middle, then sister chromatids are pulled apart.",
            "Cytokinesis splits the cytoplasm, finishing two cells.",
        ],
        "example": "Skin cells replace damaged cells by mitosis, so each new cell keeps the full chromosome set.",
        "mistake": "Mitosis is not the same as meiosis. Meiosis produces sex cells with half the chromosomes.",
    },
}


QUIZZES = {
    "python": [
        ("Which symbol starts a Python comment?", ["//", "#", "<!--", "--"], 1),
        ("What does a Python function use to return a value?", ["echo", "return", "print", "yield only"], 1),
        ("Which collection keeps items in order and can be changed?", ["tuple", "set", "list", "frozenset"], 2),
        ("What error is likely if the body of if is not indented?", ["TypeError", "IndentationError", "KeyError", "ZeroDivisionError"], 1),
        ("What does len('cat') return?", ["2", "3", "4", "'cat'"], 1),
    ],
    "react": [
        ("What does a React component return?", ["A CSS file", "JSX that describes UI", "A database row", "Only a string"], 1),
        ("Which hook stores a value that can change and re-render?", ["useState", "useMemo only", "useRef only", "useId"], 0),
        ("Props are best described as:", ["Secret server passwords", "Inputs passed into a component", "CSS class names only", "Database indexes"], 1),
        ("What happens when state changes?", ["The file is deleted", "React renders the component again", "The browser restarts", "Nothing"], 1),
        ("Which is a valid click handler in JSX?", ["onclick='go()'", "onClick={go}", "click={go}", "on-click={go}"], 1),
    ],
    "sql": [
        ("Which clause filters rows?", ["SELECT", "WHERE", "ORDER", "FROM"], 1),
        ("Which statement adds a row?", ["INSERT", "SELECT", "ALTER", "JOIN"], 0),
        ("COUNT(*) is used to:", ["Delete rows", "Count rows", "Create a table", "Sort text"], 1),
        ("A JOIN is used to:", ["Combine related tables", "Shut down the server", "Hash a password", "Compile code"], 0),
        ("An UPDATE without WHERE will:", ["Change only the first row", "Change every row", "Fail always", "Create a backup"], 1),
    ],
    "photosynthesis": [
        ("What gas do plants take in for photosynthesis?", ["Oxygen", "Nitrogen", "Carbon dioxide", "Helium"], 2),
        ("Where is chlorophyll found?", ["Nucleus", "Chloroplast", "Ribosome only", "Cell wall"], 1),
        ("What is the main sugar produced?", ["Glucose", "Salt", "DNA", "ATP only"], 0),
        ("Which is released as a by-product?", ["Carbon dioxide", "Oxygen", "Nitrogen", "Methane"], 1),
        ("Light provides:", ["The carbon atoms", "Energy", "Soil", "Water molecules from air"], 1),
    ],
    "newton": [
        ("Newton's second law is:", ["F = ma", "E = mc²", "V = IR", "a² + b² = c²"], 0),
        ("The first law is about:", ["Inertia", "Photosynthesis", "Sorting data", "Acids and bases"], 0),
        ("Action-reaction forces act on:", ["The same object", "Different objects", "Only fluids", "Only magnets"], 1),
        ("If net force is zero, a moving object:", ["Must stop", "Keeps constant velocity", "Accelerates", "Doubles its mass"], 1),
        ("A larger mass with the same force means:", ["Larger acceleration", "Smaller acceleration", "Zero mass", "Infinite speed"], 1),
    ],
    "recursion": [
        ("A base case is needed to:", ["Stop the recursive calls", "Import a library", "Open a file", "Sort a database"], 0),
        ("factorial(1) should return:", ["0", "1", "2", "undefined"], 1),
        ("Each recursive call should:", ["Make the problem larger forever", "Move toward the base case", "Ignore its argument", "Delete memory"], 1),
        ("Where are paused calls stored?", ["The call stack", "A CSS file", "The primary key", "The browser cache only"], 0),
        ("Missing a base case usually causes:", ["A faster correct answer", "Runaway calls until a crash", "A SQL join", "A correct loop"], 1),
    ],
    "database": [
        ("A primary key:", ["Can repeat in every row", "Uniquely identifies a row", "Is always a paragraph", "Stores the password"], 1),
        ("A foreign key:", ["Points to a row in another table", "Deletes the operating system", "Is a CSS color", "Hashes a file"], 0),
        ("A table is made of:", ["Rows and columns", "Only images", "CPU cores", "Git branches"], 0),
        ("A transaction should:", ["Apply half of a transfer", "Succeed completely or roll back", "Skip constraints", "Store passwords in plain text"], 1),
        ("Normalization mainly helps to:", ["Repeat the same fact in many rows", "Reduce repeated data and update errors", "Remove all keys", "Stop backups"], 1),
    ],
    "git": [
        ("A commit is:", ["A saved snapshot of changes", "A CSS class", "A database password", "A running process"], 0),
        ("git status shows:", ["The weather", "What has changed", "SQL tables", "Only deleted branches forever"], 1),
        ("A branch lets you:", ["Work on changes apart from main", "Format a disk", "Compile C automatically", "Replace HTML"], 0),
        ("Which file should stay out of Git?", [".env with passwords", "README", "source code", "tests"], 0),
        ("push is used to:", ["Upload commits to a remote", "Delete the project", "Run a quiz", "Install MySQL"], 0),
    ],
}


def _safe_eval(expr: str):
    tree = ast.parse(expr, mode="eval")

    def walk(node):
        if isinstance(node, ast.Expression):
            return walk(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
            value = walk(node.operand)
            return value if isinstance(node.op, ast.UAdd) else -value
        if isinstance(node, ast.BinOp) and type(node.op) in OPS:
            return OPS[type(node.op)](walk(node.left), walk(node.right))
        raise ValueError("unsupported expression")

    return walk(tree)


def _math_answer(question: str):
    match = re.search(r"(-?\d+(?:\.\d+)?(?:\s*[\+\-\*/%]\s*-?\d+(?:\.\d+)?)+)", question)
    if not match:
        return None
    expr = match.group(1).replace(" ", "")
    expr = expr.replace("×", "*").replace("÷", "/")
    try:
        value = _safe_eval(expr)
    except Exception:
        return None
    if isinstance(value, float) and value.is_integer():
        shown = str(int(value))
    else:
        shown = str(value)
    return (
        f"The value of {expr} is {shown}.\n\n"
        "How to work it:\n"
        "1. Read the expression from left to right, doing × and ÷ before + and − unless parentheses say otherwise.\n"
        "2. Write each intermediate result.\n"
        "3. Check the sign and whether you were asked to round.\n\n"
        f"Check: calculate {expr} again on paper. You should land on {shown}."
    )


def _format_lesson(lesson: dict, question: str) -> str:
    points = "\n".join(f"- {point}" for point in lesson["points"])
    return (
        f"{lesson['answer']}\n\n"
        f"You asked: {question.strip()}\n\n"
        f"Key points\n{points}\n\n"
        f"Example\n{lesson['example']}\n\n"
        f"Watch out\n{lesson['mistake']}\n\n"
        "Try this next: explain the same idea in two sentences without looking, then ask me about the part that felt fuzzy."
    )


def _generic_lesson(question: str) -> str:
    topic = question.strip().rstrip("?")
    return (
        f"Here is a study path for: {topic}\n\n"
        "Direct answer\n"
        f"Treat “{topic}” as one idea with a definition, a reason it matters, and one worked example. "
        "If you can say those three things, you have the core.\n\n"
        "Work through it\n"
        f"1. Write a one-sentence definition of {topic} in your own words.\n"
        "2. List the two or three parts that make the idea work.\n"
        "3. Invent a small example with real numbers, names, or a short piece of code.\n"
        "4. Say where students usually mix it up with a nearby idea.\n"
        "5. Close the notes and teach it out loud.\n\n"
        "Example prompt you can answer\n"
        f"“Give a beginner example of {topic}, then a slightly harder one, and name the difference.”\n\n"
        "Check yourself\n"
        f"If a classmate asked “why does {topic} matter?”, your answer should name a problem it solves, not only a definition."
    )


def answer_question(question: str) -> str:
    cleaned = question.strip()
    if not cleaned:
        return "Ask a study question, such as “Explain recursion” or “What is 24 * 7?”."

    math = _math_answer(cleaned)
    if math:
        return math

    lowered = cleaned.lower()
    match_key = None
    for key in LESSONS:
        if key in lowered and (match_key is None or len(key) > len(match_key)):
            match_key = key
    if match_key:
        return _format_lesson(LESSONS[match_key], cleaned)

    if re.search(r"\b(define|what is|explain|how does|why|difference between)\b", lowered):
        return _generic_lesson(cleaned)

    return _generic_lesson(cleaned)


def _public_questions(raw):
    return [
        {
            "id": index + 1,
            "question": item[0],
            "options": item[1],
            "answer": item[2],
        }
        for index, item in enumerate(raw)
    ]


def _generic_quiz(topic: str):
    label = topic.strip()
    raw = [
        (
            f"What is the best first step when learning {label}?",
            [
                f"Explain {label} in one sentence, then find an example",
                "Memorize a paragraph you do not understand",
                "Skip examples and only highlight headings",
                "Study a random different topic first",
            ],
            0,
        ),
        (
            f"Which note about {label} will help you most tomorrow?",
            [
                "A copied sentence with no example",
                "A definition plus one example in your own words",
                "Only the page number",
                "A blank heading",
            ],
            1,
        ),
        (
            f"How can you tell you understand {label}?",
            [
                "You can teach it without reading your notes",
                "You recognize the heading",
                "You own a textbook about it",
                "You highlighted every line",
            ],
            0,
        ),
        (
            f"A useful practice question on {label} asks you to:",
            [
                "Apply the idea to a new example",
                "Spell the word five times",
                "Ignore the hard part",
                "List unrelated facts",
            ],
            0,
        ),
        (
            f"If you get stuck on {label}, you should:",
            [
                "Name the exact word or step that is unclear and restudy that piece",
                "Restart the whole subject from chapter one every time",
                "Stop taking notes",
                "Change the definition so the question disappears",
            ],
            0,
        ),
    ]
    return _public_questions(raw)


def build_quiz(topic: str):
    lowered = topic.lower()
    match_key = None
    for key in QUIZZES:
        if key in lowered and (match_key is None or len(key) > len(match_key)):
            match_key = key
    if match_key:
        return _public_questions(QUIZZES[match_key])
    for key in ("database", "python", "sql"):
        if key in lowered:
            return _public_questions(QUIZZES[key])
    return _generic_quiz(topic)
