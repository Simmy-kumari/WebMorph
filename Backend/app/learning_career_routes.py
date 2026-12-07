"""FastAPI routes for Phase 5: Learning & Career Guidance Workspaces."""
from typing import Any

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, Field

from .models import User
from .security import get_current_user

router = APIRouter(prefix='/api/guidance')

LEARNING_TRACKS: dict[str, dict[str, Any]] = {
    'python': {
        'id': 'python',
        'title': 'Python Programming & Backend Foundations',
        'level': 'Beginner to Intermediate',
        'estimated_days': 14,
        'prerequisites': ['Basic computer literacy', 'Comfort with a text editor'],
        'roadmap': [
            {
                'step': 1,
                'phase': 'Days 1-3',
                'title': 'Syntax, Variables & Control Flow',
                'summary': 'Write clean Python scripts using conditionals, loops, and functions.',
                'lessons': [
                    {
                        'id': 'py-1',
                        'title': 'Data Types, Loops & Functions',
                        'duration': '35 mins',
                        'notes': 'Master lists, dicts, list comprehensions, and type-annotated functions.',
                        'example': 'def greet(name: str) -> str:\n    return f"Hello, {name}!"',
                        'doc_label': 'Official Python Tutorial',
                        'doc_url': 'https://docs.python.org/3/tutorial/',
                    },
                ],
            },
            {
                'step': 2,
                'phase': 'Days 4-8',
                'title': 'Data Structures, Files & APIs',
                'summary': 'Work with JSON, CSV, virtual environments, and HTTP requests.',
                'lessons': [
                    {
                        'id': 'py-2',
                        'title': 'Working with JSON & REST APIs',
                        'duration': '45 mins',
                        'notes': 'Parse JSON payloads safely and handle HTTP status codes cleanly.',
                        'example': 'import httpx\nresp = httpx.get("https://api.github.com")\nprint(resp.status_code)',
                        'doc_label': 'Python JSON Docs',
                        'doc_url': 'https://docs.python.org/3/library/json.html',
                    },
                ],
            },
            {
                'step': 3,
                'phase': 'Days 9-14',
                'title': 'FastAPI & Automated Testing',
                'summary': 'Build typed REST endpoints with Pydantic validation and pytest.',
                'lessons': [
                    {
                        'id': 'py-3',
                        'title': 'FastAPI Endpoints & Pytest',
                        'duration': '50 mins',
                        'notes': 'Validate request bodies with Pydantic BaseModel and write TestClient assertions.',
                        'example': 'from fastapi import FastAPI\napp = FastAPI()\n@app.get("/health")\ndef health(): return {"ok": True}',
                        'doc_label': 'FastAPI Official Docs',
                        'doc_url': 'https://fastapi.tiangolo.com/',
                    },
                ],
            },
        ],
        'quiz': [
            {
                'id': 'q-py-1',
                'question': 'Which Python structure stores unique unordered items with O(1) average lookup?',
                'options': ['list', 'tuple', 'set', 'str'],
                'correct_index': 2,
                'explanation': 'A Python set is hash-backed, enforces uniqueness, and gives O(1) average membership checks.',
            },
            {
                'id': 'q-py-2',
                'question': 'What does Pydantic provide in a FastAPI route handler?',
                'options': ['CSS styling', 'Automatic request validation & serialization', 'SQL database hosting', 'Browser rendering'],
                'correct_index': 1,
                'explanation': 'FastAPI uses Pydantic models to validate incoming JSON and serialize responses.',
            },
        ],
    },
    'react': {
        'id': 'react',
        'title': 'Modern React & Interactive UI Engineering',
        'level': 'Beginner to Intermediate',
        'estimated_days': 12,
        'prerequisites': ['HTML & CSS basics', 'JavaScript ES6+'],
        'roadmap': [
            {
                'step': 1,
                'phase': 'Days 1-4',
                'title': 'Components, Props & State',
                'summary': 'Compose reusable JSX components and manage local UI state with useState.',
                'lessons': [
                    {
                        'id': 're-1',
                        'title': 'Thinking in React Components',
                        'duration': '40 mins',
                        'notes': 'Keep components small, pass data down via props, and lift shared state up.',
                        'example': 'function Badge({ label }) {\n  return <span className="badge">{label}</span>;\n}',
                        'doc_label': 'React Official Learn',
                        'doc_url': 'https://react.dev/learn',
                    },
                ],
            },
            {
                'step': 2,
                'phase': 'Days 5-8',
                'title': 'Effects, Data Fetching & Forms',
                'summary': 'Synchronize with backend APIs cleanly and handle loading/error states.',
                'lessons': [
                    {
                        'id': 're-2',
                        'title': 'Async API Calls & Controlled Inputs',
                        'duration': '45 mins',
                        'notes': 'Use controlled form inputs and clean error banners for resilient UX.',
                        'example': 'const [query, setQuery] = useState("");\n<input value={query} onChange={(e) => setQuery(e.target.value)} />',
                        'doc_label': 'React Managing State',
                        'doc_url': 'https://react.dev/learn/managing-state',
                    },
                ],
            },
            {
                'step': 3,
                'phase': 'Days 9-12',
                'title': 'Testing with Vitest & Testing Library',
                'summary': 'Verify user-facing behavior with accessible role queries.',
                'lessons': [
                    {
                        'id': 're-3',
                        'title': 'Component Testing Best Practices',
                        'duration': '40 mins',
                        'notes': 'Query by role and visible text rather than internal implementation details.',
                        'example': 'expect(screen.getByRole("button", { name: /submit/i })).toBeInTheDocument();',
                        'doc_label': 'Testing Library Docs',
                        'doc_url': 'https://testing-library.com/docs/react-testing-library/intro/',
                    },
                ],
            },
        ],
        'quiz': [
            {
                'id': 'q-re-1',
                'question': 'Why should list items in React JSX include a stable key prop?',
                'options': [
                    'To apply CSS animations automatically',
                    'To help React identify which items changed, added, or removed',
                    'To encrypt props in the DOM',
                    'To make API calls faster',
                ],
                'correct_index': 1,
                'explanation': 'Stable keys let React reconcile list updates accurately without losing component state.',
            },
            {
                'id': 'q-re-2',
                'question': 'Which hook is used to store local interactive state in a function component?',
                'options': ['useMemo', 'useState', 'useId', 'useRef'],
                'correct_index': 1,
                'explanation': 'useState returns the current state value and a setter function that triggers re-render.',
            },
        ],
    },
    'sql': {
        'id': 'sql',
        'title': 'SQL & Relational Data Modeling',
        'level': 'Beginner to Intermediate',
        'estimated_days': 10,
        'prerequisites': ['Basic spreadsheet familiarity'],
        'roadmap': [
            {
                'step': 1,
                'phase': 'Days 1-3',
                'title': 'SELECT, WHERE, ORDER BY & Aggregates',
                'summary': 'Query, filter, and summarize tables with GROUP BY and HAVING.',
                'lessons': [
                    {
                        'id': 'sql-1',
                        'title': 'Filtering & Aggregating Sales Tables',
                        'duration': '35 mins',
                        'notes': 'Use WHERE before grouping and HAVING to filter aggregated groups.',
                        'example': 'SELECT category, SUM(revenue) AS total\nFROM sales\nGROUP BY category\nORDER BY total DESC;',
                        'doc_label': 'PostgreSQL Tutorial',
                        'doc_url': 'https://www.postgresql.org/docs/current/tutorial.html',
                    },
                ],
            },
            {
                'step': 2,
                'phase': 'Days 4-7',
                'title': 'JOINs & Relational Normalization',
                'summary': 'Combine normalized tables using INNER, LEFT, and foreign-key relationships.',
                'lessons': [
                    {
                        'id': 'sql-2',
                        'title': 'Mastering INNER & LEFT JOIN',
                        'duration': '45 mins',
                        'notes': 'Use LEFT JOIN when you want to retain unmatched rows from the primary table.',
                        'example': 'SELECT u.email, COUNT(h.id) AS runs\nFROM users u LEFT JOIN history h ON u.id = h.user_id\nGROUP BY u.email;',
                        'doc_label': 'SQLite Query Language',
                        'doc_url': 'https://www.sqlite.org/lang.html',
                    },
                ],
            },
            {
                'step': 3,
                'phase': 'Days 8-10',
                'title': 'Window Functions & Indexing',
                'summary': 'Compute running totals, rankings, and speed up lookups with indexes.',
                'lessons': [
                    {
                        'id': 'sql-3',
                        'title': 'RANK() and Running Totals',
                        'duration': '40 mins',
                        'notes': 'Window functions compute aggregates across partitions without collapsing rows.',
                        'example': 'SELECT product, revenue, RANK() OVER (ORDER BY revenue DESC) AS rnk FROM products;',
                        'doc_label': 'PostgreSQL Window Functions',
                        'doc_url': 'https://www.postgresql.org/docs/current/tutorial-window.html',
                    },
                ],
            },
        ],
        'quiz': [
            {
                'id': 'q-sql-1',
                'question': 'Which SQL clause filters groups created by GROUP BY?',
                'options': ['WHERE', 'HAVING', 'ORDER BY', 'LIMIT'],
                'correct_index': 1,
                'explanation': 'WHERE filters individual rows before grouping; HAVING filters aggregated groups.',
            },
        ],
    },
}

CAREER_PROFILES: dict[str, dict[str, Any]] = {
    'fullstack': {
        'id': 'fullstack',
        'role': 'Full-Stack Software Engineer',
        'summary': 'Builds end-to-end web products across React/TypeScript frontends, REST/GraphQL APIs, and relational databases.',
        'required_skills': ['React', 'JavaScript', 'Python', 'FastAPI', 'SQL', 'Git', 'REST APIs', 'Testing'],
        'milestones': [
            {'id': 'fs-1', 'phase': 'Foundation', 'title': 'Master Semantic HTML, CSS Grid/Flex & Modern JS', 'project': 'Responsive Portfolio + Interactive Filter App'},
            {'id': 'fs-2', 'phase': 'Backend & DB', 'title': 'Build Authenticated REST APIs with FastAPI & SQL', 'project': 'Multi-user Task & Analytics API with JWT Auth'},
            {'id': 'fs-3', 'phase': 'Production Polish', 'title': 'Automated Testing, CI & Cloud Deployment', 'project': 'Full-Stack Capstone with Vitest + Pytest'},
        ],
        'interview_focus': ['REST API design & status codes', 'React state & rendering lifecycle', 'SQL joins & indexing'],
    },
    'data_analyst': {
        'id': 'data_analyst',
        'role': 'Data & Business Intelligence Analyst',
        'summary': 'Transforms raw operational datasets into KPIs, executive dashboards, and actionable product insights.',
        'required_skills': ['SQL', 'Python', 'Pandas', 'Excel', 'Data Visualization', 'Statistics', 'Storytelling'],
        'milestones': [
            {'id': 'da-1', 'phase': 'Querying', 'title': 'Write Complex SQL Joins, CTEs & Window Functions', 'project': 'E-Commerce Cohort Retention SQL Analysis'},
            {'id': 'da-2', 'phase': 'Python & BI', 'title': 'Clean & Aggregate Datasets with Pandas + Charts', 'project': 'Automated Monthly Revenue & Margin Dashboard'},
            {'id': 'da-3', 'phase': 'Stakeholder Impact', 'title': 'Executive KPI Framing & A/B Test Readouts', 'project': 'Product Funnel Drop-off Case Study'},
        ],
        'interview_focus': ['SQL window functions', 'Metric definition & funnel diagnostics', 'Handling missing/dirty data'],
    },
    'ai_engineer': {
        'id': 'ai_engineer',
        'role': 'Applied AI / LLM Engineer',
        'summary': 'Integrates LLMs, structured outputs, RAG pipelines, and evaluation harnesses into reliable user applications.',
        'required_skills': ['Python', 'FastAPI', 'Prompt Engineering', 'Structured JSON', 'RAG', 'Evaluation', 'React'],
        'milestones': [
            {'id': 'ai-1', 'phase': 'Core APIs', 'title': 'Structured Outputs, Tool Calling & Fallbacks', 'project': 'Intent Classifier with Deterministic Schema Guardrails'},
            {'id': 'ai-2', 'phase': 'Retrieval', 'title': 'Embeddings, Chunking & Grounded Citations', 'project': 'Document Q&A Assistant with Source Verification'},
            {'id': 'ai-3', 'phase': 'Evals & Safety', 'title': 'Automated Eval Suites, Latency & Cost Controls', 'project': 'Regression Benchmark Suite for AI Workflows'},
        ],
        'interview_focus': ['Prompt reliability & JSON schema validation', 'RAG failure modes & evals', 'Latency & caching'],
    },
}


class SkillGapRequest(BaseModel):
    role_id: str = 'fullstack'
    current_skills: list[str] = Field(default_factory=list)


class LearningResourcesRequest(BaseModel):
    topic: str = Field(min_length=1, max_length=120)


EXTRA_TOPIC_RESOURCES: dict[str, dict[str, Any]] = {
    'java': {
        'title': 'Java Programming & OOP',
        'videos': [
            {
                'title': 'Java Tutorial for Beginners',
                'channel': 'Programming with Mosh',
                'url': 'https://www.youtube.com/watch?v=eIrMbAQSU34',
                'thumbnail_url': 'https://img.youtube.com/vi/eIrMbAQSU34/hqdefault.jpg',
            },
        ],
        'reading_materials': [
            {
                'title': 'The Java Tutorials (Official Oracle)',
                'description': 'Official guide to Java classes, objects, interfaces, and collections.',
                'source': 'Oracle Docs',
                'url': 'https://docs.oracle.com/javase/tutorial/',
                'read_time': '15 min read',
            },
        ],
    },
    'excel': {
        'title': 'Microsoft Excel & Data Formulas',
        'videos': [
            {
                'title': 'Excel Tutorial for Beginners',
                'channel': 'Kevin Stratvert',
                'url': 'https://www.youtube.com/watch?v=rwbho0CgEAE',
                'thumbnail_url': 'https://img.youtube.com/vi/rwbho0CgEAE/hqdefault.jpg',
            },
        ],
        'reading_materials': [
            {
                'title': 'Excel Training & Formulas',
                'description': 'Learn VLOOKUP, XLOOKUP, PivotTables, and charts.',
                'source': 'Microsoft Support',
                'url': 'https://support.microsoft.com/en-us/excel',
                'read_time': '10 min read',
            },
        ],
    },
    'digital marketing': {
        'title': 'Digital Marketing & SEO Foundations',
        'videos': [],
        'reading_materials': [
            {
                'title': 'SEO Starter Guide',
                'description': 'Official Google guide to search engine optimization and content discoverability.',
                'source': 'Google Developers',
                'url': 'https://developers.google.com/search/docs/fundamentals/seo-starter-guide',
                'read_time': '12 min read',
            },
        ],
    },
    'communication': {
        'title': 'Professional Communication & Presentation Skills',
        'videos': [],
        'reading_materials': [
            {
                'title': 'Effective Business Communication',
                'description': 'Structured frameworks for clear writing, active listening, and stakeholder updates.',
                'source': 'Harvard Business Review',
                'url': 'https://hbr.org/topic/subject/communication',
                'read_time': '8 min read',
            },
        ],
    },
    'docker': {
        'title': 'Docker Containers & Deployment',
        'videos': [
            {
                'title': 'Docker Tutorial for Beginners',
                'channel': 'TechWorld with Nana',
                'url': 'https://www.youtube.com/watch?v=3c-iBn73dDE',
                'thumbnail_url': 'https://img.youtube.com/vi/3c-iBn73dDE/hqdefault.jpg',
            },
        ],
        'reading_materials': [
            {
                'title': 'Docker Get Started Guide',
                'description': 'Build images, run containers, and compose multi-service apps.',
                'source': 'Docker Docs',
                'url': 'https://docs.docker.com/get-started/',
                'read_time': '12 min read',
            },
        ],
    },
}


def resolve_learning_track(prompt: str = '', topic: str | None = None) -> dict[str, Any]:
    key = (topic or '').strip().lower()
    lower = (prompt or '').lower()
    if key not in LEARNING_TRACKS:
        if any(w in lower for w in ('react', 'frontend', 'javascript', 'ui')):
            key = 'react'
        elif any(w in lower for w in ('sql', 'database', 'postgres', 'sqlite')):
            key = 'sql'
        else:
            key = 'python'

    track = dict(LEARNING_TRACKS[key])
    # Attach verified videos & reading materials
    default_videos = {
        'python': [
            {
                'title': 'Python for Beginners - Full Course',
                'channel': 'freeCodeCamp.org',
                'url': 'https://www.youtube.com/watch?v=rfscVS0vtbw',
                'thumbnail_url': 'https://img.youtube.com/vi/rfscVS0vtbw/hqdefault.jpg',
            },
        ],
        'react': [
            {
                'title': 'React Course - Beginner Tutorial',
                'channel': 'freeCodeCamp.org',
                'url': 'https://www.youtube.com/watch?v=bMknfKXIFA8',
                'thumbnail_url': 'https://img.youtube.com/vi/bMknfKXIFA8/hqdefault.jpg',
            },
        ],
        'sql': [
            {
                'title': 'SQL Tutorial - Full Database Course',
                'channel': 'freeCodeCamp.org',
                'url': 'https://www.youtube.com/watch?v=HXV3zeQKqGY',
                'thumbnail_url': 'https://img.youtube.com/vi/HXV3zeQKqGY/hqdefault.jpg',
            },
        ],
    }
    default_readings = {
        'python': [
            {
                'title': 'The Python Tutorial',
                'description': 'Official introduction to Python data structures, modules, and standard library.',
                'source': 'Python.org',
                'url': 'https://docs.python.org/3/tutorial/',
                'read_time': '15 min read',
            },
            {
                'title': 'FastAPI Tutorial - User Guide',
                'description': 'Step-by-step guide to building typed REST APIs with Pydantic.',
                'source': 'FastAPI Docs',
                'url': 'https://fastapi.tiangolo.com/tutorial/',
                'read_time': '12 min read',
            },
        ],
        'react': [
            {
                'title': 'Describing the UI',
                'description': 'Learn components, JSX, props, and conditional rendering in React.',
                'source': 'React.dev',
                'url': 'https://react.dev/learn/describing-the-ui',
                'read_time': '10 min read',
            },
            {
                'title': 'MDN Web Docs: JavaScript Guide',
                'description': 'Core JavaScript concepts used in modern React applications.',
                'source': 'MDN Web Docs',
                'url': 'https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide',
                'read_time': '14 min read',
            },
        ],
        'sql': [
            {
                'title': 'PostgreSQL Tutorial',
                'description': 'Learn SQL queries, joins, aggregates, and relational tables.',
                'source': 'PostgreSQL Docs',
                'url': 'https://www.postgresql.org/docs/current/tutorial.html',
                'read_time': '12 min read',
            },
        ],
    }

    # Check if prompt/topic matches an extra topic (e.g., Java, Excel, Digital Marketing, Communication, Docker)
    matched_extra = None
    search_str = f'{key} {lower}'.strip()
    for extra_key, extra_val in EXTRA_TOPIC_RESOURCES.items():
        if extra_key in search_str:
            matched_extra = extra_val
            break

    is_curated = (
        any(w in lower for w in ('python', 'react', 'frontend', 'javascript', 'sql', 'database', 'postgres', 'sqlite'))
        or (topic or '').strip().lower() in LEARNING_TRACKS
        or matched_extra is not None
    )

    if matched_extra:
        track['title'] = matched_extra['title']
        track['videos'] = matched_extra['videos']
        track['reading_materials'] = matched_extra['reading_materials']
    elif is_curated:
        track['videos'] = default_videos.get(key, [])
        track['reading_materials'] = default_readings.get(key, [])
    else:
        custom_title = (prompt or topic or 'Custom Learning Topic').strip().rstrip('.')[:80]
        track = {
            'id': 'custom',
            'title': custom_title,
            'level': 'Specialized / Exploratory',
            'estimated_days': 14,
            'prerequisites': ['Curiosity & foundational problem-solving'],
            'roadmap': [
                {
                    'step': 1,
                    'phase': 'Days 1-4',
                    'title': f'Core Principles of {custom_title}',
                    'summary': 'Understand the fundamental concepts, terminology, and safety/ethics constraints.',
                    'lessons': [
                        {
                            'id': 'custom-1',
                            'title': 'Foundational Concepts & Scope',
                            'duration': '40 mins',
                            'notes': f'Break {custom_title} into smaller subsystems and identify verified academic/industry references.',
                        },
                    ],
                },
                {
                    'step': 2,
                    'phase': 'Days 5-10',
                    'title': 'Tools, Simulation & Architecture',
                    'summary': 'Explore standard simulation tools, hardware/software interfaces, and design patterns.',
                    'lessons': [],
                },
                {
                    'step': 3,
                    'phase': 'Days 11-14',
                    'title': 'Prototype & Evaluation',
                    'summary': 'Build a small proof-of-concept or design document and review edge cases.',
                    'lessons': [],
                },
            ],
            'quiz': [],
            'videos': [],
            'reading_materials': [],
        }

    return {
        'selected_track': track,
        'available_tracks': [
            {'id': t['id'], 'title': t['title'], 'level': t['level'], 'estimated_days': t['estimated_days']}
            for t in LEARNING_TRACKS.values()
        ],
    }


def resolve_career_profile(prompt: str = '', role_id: str | None = None, current_skills: list[str] | None = None) -> dict[str, Any]:
    key = (role_id or '').strip().lower()
    lower = (prompt or '').lower()
    profile = None

    if key in CAREER_PROFILES:
        profile = CAREER_PROFILES[key]
    elif any(w in lower for w in ('data analyst', 'business intelligence', 'analytics', 'bi ')):
        profile = CAREER_PROFILES['data_analyst']
    elif any(w in lower for w in ('ai engineer', 'llm engineer', 'machine learning engineer')):
        profile = CAREER_PROFILES['ai_engineer']
    elif any(w in lower for w in ('fullstack', 'full-stack', 'full stack', 'software engineer', 'web developer')) or not prompt.strip():
        profile = CAREER_PROFILES['fullstack']
    else:
        custom_role = prompt.strip().rstrip('.')[:70]
        profile = {
            'id': 'custom_role',
            'role': custom_role,
            'summary': f'Specialized career roadmap tailored for {custom_role}.',
            'required_skills': ['Domain Research', 'Systems Design', 'Python', 'Data Analysis', 'Communication', 'Ethics & Safety'],
            'milestones': [
                {'id': 'cr-1', 'phase': 'Foundation', 'title': f'Core Domain & Technical Foundations for {custom_role}', 'project': 'Domain Literature & Feasibility Brief'},
                {'id': 'cr-2', 'phase': 'Applied', 'title': 'Simulation, Prototyping & Interdisciplinary Tools', 'project': 'End-to-End Prototype or Case Study'},
                {'id': 'cr-3', 'phase': 'Readiness', 'title': 'Portfolio Review, Safety Standards & Interviews', 'project': 'Capstone Presentation'},
            ],
            'interview_focus': ['First-principles problem solving', 'System constraints & trade-offs', 'Cross-disciplinary collaboration'],
        }
    user_skills = current_skills if current_skills is not None else ['Python', 'Git']
    user_lower = {s.strip().lower() for s in user_skills if s.strip()}

    matched = [s for s in profile['required_skills'] if s.lower() in user_lower]
    missing = [s for s in profile['required_skills'] if s.lower() not in user_lower]
    readiness_pct = round((len(matched) / len(profile['required_skills'])) * 100) if profile['required_skills'] else 0

    return {
        'selected_profile': profile,
        'available_roles': [
            {'id': p['id'], 'role': p['role']}
            for p in CAREER_PROFILES.values()
        ],
        'skill_gap': {
            'current_skills': user_skills,
            'matched_skills': matched,
            'missing_skills': missing,
            'readiness_pct': readiness_pct,
        },
    }


@router.get('/learning')
def get_learning_track(
    topic: str = Query(default='python'),
    current_user: User = Depends(get_current_user),
):
    return resolve_learning_track(topic=topic)


@router.post('/learning/resources')
def get_learning_resources_for_topic(
    payload: LearningResourcesRequest,
    current_user: User = Depends(get_current_user),
):
    data = resolve_learning_track(prompt=payload.topic, topic=payload.topic)
    track = data['selected_track']
    return {
        'topic': payload.topic,
        'title': track['title'],
        'videos': track.get('videos', []),
        'reading_materials': track.get('reading_materials', []),
        'roadmap': track.get('roadmap', []),
    }


@router.get('/career')
def get_career_profile(
    role_id: str = Query(default='fullstack'),
    current_user: User = Depends(get_current_user),
):
    return resolve_career_profile(role_id=role_id)


@router.post('/career/skill-gap')
def analyze_skill_gap(
    payload: SkillGapRequest,
    current_user: User = Depends(get_current_user),
):
    return resolve_career_profile(role_id=payload.role_id, current_skills=payload.current_skills)
