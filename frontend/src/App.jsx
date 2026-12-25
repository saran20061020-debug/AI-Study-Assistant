import { useEffect, useState } from "react";
import {
  LayoutDashboard, Bot, BookOpen, CalendarDays,
  FileText, Brain, Settings, Search, Bell,
  Clock, Target, TrendingUp, Plus, Send,
  CheckCircle2, Sparkles, Menu, X, LogOut, Trash2
} from "lucide-react";
import "./App.css";
import {
  askTutor,
  createNote,
  createQuiz,
  createTask,
  deleteNote,
  deleteTask,
  getDashboard,
  getMaterials,
  getNotes,
  getStudentProfile,
  getTasks,
  getTutorMessages,
  loginStudent,
  logoutStudent,
  registerStudent,
  submitQuiz,
  updateNote,
  updateTask,
  uploadMaterial,
} from "./api";

const navItems = [
  { name: "Dashboard", icon: LayoutDashboard },
  { name: "AI Tutor", icon: Bot },
  { name: "My Notes", icon: FileText },
  { name: "Study Planner", icon: CalendarDays },
  { name: "Quizzes", icon: Brain },
];

const emptyDashboard = {
  study_hours: 0,
  tasks_completed: 0,
  tasks_total: 0,
  quiz_average: 0,
  study_streak: 0,
  goal_percent: 0,
  weekly: [0, 0, 0, 0, 0, 0, 0],
};

function isoDate(value = new Date()) {
  const copy = new Date(value.getTime() - value.getTimezoneOffset() * 60000);
  return copy.toISOString().slice(0, 10);
}

function greeting() {
  const hour = new Date().getHours();
  if (hour < 12) return "Good morning";
  if (hour < 17) return "Good afternoon";
  return "Good evening";
}

function weekDays() {
  const today = new Date();
  const monday = new Date(today);
  monday.setDate(today.getDate() - ((today.getDay() + 6) % 7));
  return Array.from({ length: 7 }, (_, index) => {
    const day = new Date(monday);
    day.setDate(monday.getDate() + index);
    return day;
  });
}

function matches(query, ...parts) {
  const needle = query.trim().toLowerCase();
  if (!needle) return true;
  return parts.join(" ").toLowerCase().includes(needle);
}

export default function App() {
  const [active, setActive] = useState("Dashboard");
  const [menuOpen, setMenuOpen] = useState(false);
  const [student, setStudent] = useState(null);
  const [authLoading, setAuthLoading] = useState(true);
  const [authMode, setAuthMode] = useState("login");
  const [fullName, setFullName] = useState("");
  const [loginEmail, setLoginEmail] = useState("");
  const [loginPassword, setLoginPassword] = useState("");
  const [authError, setAuthError] = useState("");
  const [loginLoading, setLoginLoading] = useState(false);
  const [search, setSearch] = useState("");
  const [showAlerts, setShowAlerts] = useState(false);
  const [pageError, setPageError] = useState("");
  const [tasks, setTasks] = useState([]);
  const [notes, setNotes] = useState([]);
  const [materials, setMaterials] = useState([]);
  const [messages, setMessages] = useState([]);
  const [dashboard, setDashboard] = useState(emptyDashboard);

  useEffect(() => {
    async function loadProfile() {
      const token = sessionStorage.getItem("studyai_token");
      if (!token) {
        setAuthLoading(false);
        return;
      }
      try {
        setStudent(await getStudentProfile());
      } catch (error) {
        console.error(error);
      } finally {
        setAuthLoading(false);
      }
    }
    loadProfile();
  }, []);

  useEffect(() => {
    if (!student) return;
    refreshStudyData();
  }, [student]);

  async function refreshStudyData() {
    try {
      const [nextTasks, nextNotes, nextMaterials, nextDashboard, history] = await Promise.all([
        getTasks(),
        getNotes(),
        getMaterials(),
        getDashboard(),
        getTutorMessages(),
      ]);
      setTasks(nextTasks);
      setNotes(nextNotes);
      setMaterials(nextMaterials);
      setDashboard(nextDashboard);
      setMessages(history);
      setPageError("");
    } catch (error) {
      setPageError(error.message);
    }
  }

  async function handleLogin(event) {
    event.preventDefault();
    setAuthError("");
    setLoginLoading(true);
    try {
      if (authMode === "register") {
        await registerStudent(fullName, loginEmail, loginPassword);
      }
      await loginStudent(loginEmail, loginPassword);
      setStudent(await getStudentProfile());
      setLoginPassword("");
    } catch (error) {
      setAuthError(error.message || "Unable to connect to the backend");
    } finally {
      setLoginLoading(false);
    }
  }

  function handleLogout() {
    logoutStudent();
    setStudent(null);
    setTasks([]);
    setNotes([]);
    setMaterials([]);
    setMessages([]);
    setDashboard(emptyDashboard);
    setLoginPassword("");
    setAuthError("");
    setActive("Dashboard");
  }

  function openSection(name) {
    setActive(name);
    setMenuOpen(false);
    setShowAlerts(false);
  }

  const today = isoDate();
  const openToday = tasks.filter((task) => task.task_date === today && !task.done);
  const visibleTasks = tasks.filter((task) => matches(search, task.title, task.scheduled_time, task.task_date));
  const visibleNotes = notes.filter((note) => matches(search, note.title, note.content));

  if (authLoading) {
    return (
      <div className="auth-screen">
        <Sparkles size={24} /> Loading StudyAI...
      </div>
    );
  }

  if (!student) {
    return (
      <div className="auth-screen">
        <form className="auth-card auth-form" onSubmit={handleLogin}>
          <div style={{ textAlign: "center" }}>
            <Sparkles size={35} color="#7856e8" />
            <h1 style={{ marginBottom: "5px" }}>
              Study<span style={{ color: "#7856e8" }}>AI</span>
            </h1>
            <h2>{authMode === "login" ? "Student Login" : "Create your account"}</h2>
            <p>
              {authMode === "login"
                ? "Welcome back. Sign in to continue learning."
                : "Save notes, plan study time, and practice with quizzes."}
            </p>
          </div>

          {authMode === "register" && (
            <>
              <label>Full name</label>
              <input
                value={fullName}
                onChange={(event) => setFullName(event.target.value)}
                placeholder="Your name"
                minLength={2}
                required
              />
            </>
          )}

          <label>Email address</label>
          <input
            type="email"
            placeholder="you@email.com"
            value={loginEmail}
            onChange={(event) => setLoginEmail(event.target.value)}
            required
          />

          <label>Password</label>
          <input
            type="password"
            placeholder={authMode === "register" ? "At least 8 characters" : "Enter your password"}
            value={loginPassword}
            onChange={(event) => setLoginPassword(event.target.value)}
            minLength={authMode === "register" ? 8 : undefined}
            required
          />

          {authError && <p className="banner">{authError}</p>}

          <button className="primary-button" type="submit" disabled={loginLoading} style={{ width: "100%" }}>
            {loginLoading ? "Please wait..." : authMode === "login" ? "Login" : "Create account"}
          </button>

          <p style={{ textAlign: "center", fontSize: "13px" }}>
            {authMode === "login" ? "New here?" : "Already have an account?"}{" "}
            <button
              type="button"
              className="auth-switch"
              onClick={() => {
                setAuthMode(authMode === "login" ? "register" : "login");
                setAuthError("");
              }}
            >
              {authMode === "login" ? "Create an account" : "Sign in"}
            </button>
          </p>
        </form>
      </div>
    );
  }

  return (
    <div className="app">
      <aside className={`sidebar ${menuOpen ? "open" : ""}`}>
        <div className="brand">
          <div className="brand-icon"><Sparkles size={23} /></div>
          <span>Study<span className="brand-accent">AI</span></span>
          <button className="close-menu" onClick={() => setMenuOpen(false)}><X /></button>
        </div>

        <div className="nav-label">MENU</div>
        <nav>
          {navItems.map((item) => {
            const Icon = item.icon;
            return (
              <button
                key={item.name}
                className={`nav-item ${active === item.name ? "active" : ""}`}
                onClick={() => openSection(item.name)}
              >
                <Icon size={19} />
                <span>{item.name}</span>
              </button>
            );
          })}
        </nav>

        <div className="nav-label settings-label">PREFERENCES</div>
        <button className={`nav-item ${active === "Settings" ? "active" : ""}`} onClick={() => openSection("Settings")}>
          <Settings size={19} />
          <span>Settings</span>
        </button>

        <div className="sidebar-bottom">
          <div className="upgrade-card">
            <Sparkles size={22} />
            <h3>Study smarter</h3>
            <p>{openToday.length} task{openToday.length === 1 ? "" : "s"} still open today.</p>
          </div>
          <div className="profile">
            <div className="avatar">{student.full_name.charAt(0).toUpperCase()}</div>
            <div style={{ minWidth: 0 }}>
              <strong>{student.full_name}</strong>
              <small>{student.email}</small>
            </div>
          </div>
          <button className="nav-item" onClick={handleLogout} style={{ marginTop: "12px" }}>
            <LogOut size={19} />
            <span>Logout</span>
          </button>
        </div>
      </aside>

      {menuOpen && <div className="overlay" onClick={() => setMenuOpen(false)} />}

      <main className="main">
        <header className="topbar">
          <button className="menu-button" onClick={() => setMenuOpen(true)}><Menu /></button>
          <div className="search-box">
            <Search size={18} />
            <input
              placeholder="Search notes and tasks..."
              value={search}
              onChange={(event) => setSearch(event.target.value)}
            />
          </div>
          <div className="top-actions">
            <div className="bell-wrap">
              <button className="icon-button" onClick={() => setShowAlerts((open) => !open)}>
                <Bell size={20} />
              </button>
              {openToday.length > 0 && <span className="bell-count">{openToday.length}</span>}
              {showAlerts && (
                <div className="bell-panel">
                  <strong>Today</strong>
                  {openToday.length === 0 && <p>You are caught up.</p>}
                  {openToday.map((task) => <p key={task.id}>{task.title}</p>)}
                </div>
              )}
            </div>
            <div className="avatar top-avatar">{student.full_name.charAt(0).toUpperCase()}</div>
          </div>
        </header>

        <div className="content">
          {pageError && <p className="banner">{pageError}</p>}
          {active === "Dashboard" && (
            <Dashboard
              student={student}
              dashboard={dashboard}
              tasks={visibleTasks.filter((task) => task.task_date === today)}
              onOpenTutor={() => openSection("AI Tutor")}
              onToggle={async (task) => {
                await updateTask(task.id, { done: !task.done });
                await refreshStudyData();
              }}
              onAdd={async (title) => {
                await createTask({ title, scheduled_time: "Anytime", task_date: today });
                await refreshStudyData();
              }}
            />
          )}
          {active === "AI Tutor" && (
            <Tutor
              messages={messages}
              onAsk={async (message) => {
                await askTutor(message);
                setMessages(await getTutorMessages());
              }}
            />
          )}
          {active === "My Notes" && (
            <Notes
              notes={visibleNotes}
              materials={materials}
              onCreate={async (note) => {
                await createNote(note);
                await refreshStudyData();
              }}
              onUpdate={async (id, note) => {
                await updateNote(id, note);
                await refreshStudyData();
              }}
              onDelete={async (id) => {
                await deleteNote(id);
                await refreshStudyData();
              }}
              onUpload={async (title, file) => {
                await uploadMaterial(title, file);
                await refreshStudyData();
              }}
            />
          )}
          {active === "Study Planner" && (
            <Planner
              tasks={visibleTasks}
              onCreate={async (task) => {
                await createTask(task);
                await refreshStudyData();
              }}
              onToggle={async (task) => {
                await updateTask(task.id, { done: !task.done });
                await refreshStudyData();
              }}
              onDelete={async (id) => {
                await deleteTask(id);
                await refreshStudyData();
              }}
            />
          )}
          {active === "Quizzes" && <Quizzes />}
          {active === "Settings" && (
            <SettingsPage student={student} onLogout={handleLogout} />
          )}
        </div>
      </main>
    </div>
  );
}

function Dashboard({ student, dashboard, tasks, onOpenTutor, onToggle, onAdd }) {
  const [title, setTitle] = useState("");
  const firstName = student.full_name.split(" ")[0];
  const goal = dashboard.goal_percent || 0;

  return (
    <>
      <section className="welcome">
        <div>
          <span className="eyebrow">YOUR LEARNING SPACE</span>
          <h1>{greeting()}, {firstName}!</h1>
          <p>Your tasks, notes, and quiz scores are saved to your account.</p>
        </div>
        <div className="date-chip">
          <CalendarDays size={17} />
          {new Date().toLocaleDateString(undefined, { weekday: "long", month: "long", day: "numeric" })}
        </div>
      </section>

      <section className="stats-grid">
        <StatCard icon={Clock} title="Study Hours" value={String(dashboard.study_hours)} note="Completed tasks this week" />
        <StatCard icon={Target} title="Tasks Completed" value={`${dashboard.tasks_completed}/${dashboard.tasks_total}`} note="Today's progress" />
        <StatCard icon={Brain} title="Quiz Average" value={`${dashboard.quiz_average}%`} note="From finished quizzes" />
        <StatCard icon={TrendingUp} title="Study Streak" value={`${dashboard.study_streak} Days`} note="Days with a finished task" />
      </section>

      <section className="dashboard-grid">
        <div className="panel progress-panel">
          <div className="panel-heading">
            <div>
              <h2>Weekly Study Activity</h2>
              <p>Finished tasks this week</p>
            </div>
            <span className="tag">This week</span>
          </div>
          <div className="chart">
            {(dashboard.weekly || []).map((height, index) => (
              <div className="chart-column" key={index}>
                <div className="bar-track">
                  <div className="bar" style={{ height: `${height}%` }} />
                </div>
                <small>{["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"][index]}</small>
              </div>
            ))}
          </div>
        </div>

        <div className="panel goal-panel">
          <div className="panel-heading">
            <div>
              <h2>Daily Goal</h2>
              <p>Tasks finished today</p>
            </div>
            <Target size={21} className="purple-icon" />
          </div>
          <div
            className="goal-circle"
            style={{ background: `conic-gradient(#705ce9 ${goal}%, #eeeefe ${goal}% 100%)` }}
          >
            <div>
              <strong>{goal}%</strong>
              <small>Completed</small>
            </div>
          </div>
          <p className="goal-caption">
            {goal === 100 ? "Today's list is done." : "Finish today's tasks to close the ring."}
          </p>
        </div>

        <div className="panel tasks-panel">
          <div className="panel-heading">
            <div>
              <h2>Today's Tasks</h2>
              <p>Saved to your study plan</p>
            </div>
          </div>
          <form
            className="row-actions"
            style={{ marginTop: 16 }}
            onSubmit={async (event) => {
              event.preventDefault();
              if (!title.trim()) return;
              await onAdd(title.trim());
              setTitle("");
            }}
          >
            <input
              value={title}
              onChange={(event) => setTitle(event.target.value)}
              placeholder="Add a study task"
              style={{ flex: 1, border: "1px solid #e4e4ee", borderRadius: 8, padding: "10px 12px" }}
            />
            <button className="small-action" type="submit"><Plus size={16} /> Add</button>
          </form>
          <div className="task-list">
            {tasks.length === 0 && <p className="muted">No tasks for today yet.</p>}
            {tasks.map((task) => (
              <div className="task" key={task.id}>
                <button className={`task-check ${task.done ? "checked" : ""}`} onClick={() => onToggle(task)}>
                  {task.done && <CheckCircle2 size={18} />}
                </button>
                <div className="task-info">
                  <strong className={task.done ? "completed" : ""}>{task.title}</strong>
                  <small><Clock size={12} /> {task.scheduled_time}</small>
                </div>
              </div>
            ))}
          </div>
        </div>

        <div className="ai-card">
          <div className="ai-card-icon"><Sparkles size={25} /></div>
          <span className="ai-label">YOUR AI LEARNING PARTNER</span>
          <h2>Learn anything with AI.</h2>
          <p>Ask for an explanation, a worked example, or a calculation. Answers stay in your tutor history.</p>
          <button onClick={onOpenTutor}>Open AI Tutor <span>→</span></button>
          <div className="ai-decoration">✦</div>
        </div>
      </section>
    </>
  );
}

function Tutor({ messages, onAsk }) {
  const [question, setQuestion] = useState("");
  const [sending, setSending] = useState(false);
  const [error, setError] = useState("");

  async function sendMessage(event) {
    event.preventDefault();
    if (!question.trim() || sending) return;
    const text = question.trim();
    setQuestion("");
    setSending(true);
    setError("");
    try {
      await onAsk(text);
    } catch (err) {
      setError(err.message);
    } finally {
      setSending(false);
    }
  }

  return (
    <section className="panel tutor-panel">
      <span className="eyebrow">AI LEARNING PARTNER</span>
      <h1><Sparkles size={27} /> AI Study Tutor</h1>
      <p>Ask about a topic, or try a sum such as 24 * 7. Lessons cover Python, React, SQL, science, and more.</p>
      <div className="chat-messages">
        {messages.length === 0 && (
          <div className="empty-chat">
            <Bot size={45} />
            <h2>What would you like to learn?</h2>
            <p>Try “Explain recursion” or “What is photosynthesis?”</p>
          </div>
        )}
        {messages.map((message) => (
          <div className={`message ${message.role}`} key={message.id}>{message.text}</div>
        ))}
        {sending && <div className="message assistant">Working through that...</div>}
      </div>
      {error && <p className="banner">{error}</p>}
      <form className="chat-form" onSubmit={sendMessage}>
        <input
          value={question}
          onChange={(event) => setQuestion(event.target.value)}
          placeholder="Ask your study question..."
        />
        <button type="submit" disabled={sending}><Send size={19} /></button>
      </form>
    </section>
  );
}

function Notes({ notes, materials, onCreate, onUpdate, onDelete, onUpload }) {
  const [title, setTitle] = useState("");
  const [content, setContent] = useState("");
  const [editing, setEditing] = useState(null);
  const [fileTitle, setFileTitle] = useState("");
  const [file, setFile] = useState(null);
  const [error, setError] = useState("");

  async function saveNote(event) {
    event.preventDefault();
    setError("");
    try {
      if (editing) {
        await onUpdate(editing, { title, content });
        setEditing(null);
      } else {
        await onCreate({ title, content });
      }
      setTitle("");
      setContent("");
    } catch (err) {
      setError(err.message);
    }
  }

  return (
    <section>
      <div className="page-head">
        <div>
          <span className="eyebrow">NOTES</span>
          <h1><FileText size={24} /> My Notes</h1>
          <p>Write revision notes and keep PDF study files with your account.</p>
        </div>
      </div>
      <form className="panel stack-form" onSubmit={saveNote}>
        <input value={title} onChange={(event) => setTitle(event.target.value)} placeholder="Note title" required />
        <textarea value={content} onChange={(event) => setContent(event.target.value)} placeholder="Write the idea in your own words..." required />
        {error && <p className="banner">{error}</p>}
        <div className="row-actions">
          <button className="primary-button" type="submit">{editing ? "Save changes" : "Save note"}</button>
          {editing && (
            <button className="ghost-button" type="button" onClick={() => { setEditing(null); setTitle(""); setContent(""); }}>
              Cancel
            </button>
          )}
        </div>
      </form>

      <div className="note-grid">
        {notes.length === 0 && <p className="muted">No notes match this search yet.</p>}
        {notes.map((note) => (
          <article className="note-card" key={note.id}>
            <h3>{note.title}</h3>
            <p>{note.content}</p>
            <div className="row-actions">
              <button className="text-button" onClick={() => { setEditing(note.id); setTitle(note.title); setContent(note.content); }}>Edit</button>
              <button className="text-button" onClick={() => onDelete(note.id)}><Trash2 size={14} /> Delete</button>
            </div>
          </article>
        ))}
      </div>

      <form
        className="panel stack-form"
        style={{ marginTop: 18 }}
        onSubmit={async (event) => {
          event.preventDefault();
          if (!file) return;
          setError("");
          try {
            await onUpload(fileTitle || file.name, file);
            setFileTitle("");
            setFile(null);
            event.target.reset();
          } catch (err) {
            setError(err.message);
          }
        }}
      >
        <h2 style={{ margin: 0, fontSize: 16 }}><BookOpen size={18} /> PDF study files</h2>
        <input value={fileTitle} onChange={(event) => setFileTitle(event.target.value)} placeholder="File title" required />
        <input type="file" accept="application/pdf,.pdf" onChange={(event) => setFile(event.target.files?.[0] || null)} required />
        <button className="primary-button" type="submit">Upload PDF</button>
        <div className="material-list">
          {materials.map((item) => (
            <div className="note-card" key={item.id}>
              <h3>{item.title}</h3>
              <p>{item.filename}</p>
            </div>
          ))}
          {materials.length === 0 && <p className="muted">No PDFs uploaded yet.</p>}
        </div>
      </form>
    </section>
  );
}

function Planner({ tasks, onCreate, onToggle, onDelete }) {
  const days = weekDays();
  const [selected, setSelected] = useState(isoDate());
  const [title, setTitle] = useState("");
  const [time, setTime] = useState("09:00 AM");
  const [error, setError] = useState("");
  const dayTasks = tasks.filter((task) => task.task_date === selected);

  return (
    <section>
      <div className="page-head">
        <div>
          <span className="eyebrow">PLANNER</span>
          <h1>Study Planner</h1>
          <p>Put each task on a day. Checking it off updates your streak and weekly chart.</p>
        </div>
      </div>
      <div className="week-strip" style={{ marginBottom: 16 }}>
        {days.map((day) => {
          const value = isoDate(day);
          return (
            <button
              key={value}
              className={`week-day ${value === selected ? "active" : ""}`}
              onClick={() => setSelected(value)}
            >
              <strong>{day.toLocaleDateString(undefined, { weekday: "short" })}</strong>
              <small>{day.getDate()}</small>
            </button>
          );
        })}
      </div>
      <form
        className="panel stack-form"
        onSubmit={async (event) => {
          event.preventDefault();
          setError("");
          try {
            await onCreate({ title, scheduled_time: time, task_date: selected });
            setTitle("");
          } catch (err) {
            setError(err.message);
          }
        }}
      >
        <input value={title} onChange={(event) => setTitle(event.target.value)} placeholder="What will you study?" required />
        <input value={time} onChange={(event) => setTime(event.target.value)} placeholder="Time" />
        {error && <p className="banner">{error}</p>}
        <button className="primary-button" type="submit"><Plus size={16} /> Add to {selected}</button>
      </form>
      <div className="panel">
        {dayTasks.length === 0 && <p className="muted">Nothing planned for this day.</p>}
        {dayTasks.map((task) => (
          <div className="task" key={task.id}>
            <button className={`task-check ${task.done ? "checked" : ""}`} onClick={() => onToggle(task)}>
              {task.done && <CheckCircle2 size={18} />}
            </button>
            <div className="task-info">
              <strong className={task.done ? "completed" : ""}>{task.title}</strong>
              <small><Clock size={12} /> {task.scheduled_time}</small>
            </div>
            <button className="text-button" onClick={() => onDelete(task.id)}>Delete</button>
          </div>
        ))}
      </div>
    </section>
  );
}

function Quizzes() {
  const [topic, setTopic] = useState("Python");
  const [quiz, setQuiz] = useState(null);
  const [answers, setAnswers] = useState({});
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function generate(event) {
    event.preventDefault();
    setLoading(true);
    setError("");
    setResult(null);
    try {
      const next = await createQuiz(topic);
      setQuiz(next);
      setAnswers({});
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  async function finish(event) {
    event.preventDefault();
    if (!quiz) return;
    if (Object.keys(answers).length !== quiz.questions.length) {
      setError("Choose an answer for every question.");
      return;
    }
    setLoading(true);
    setError("");
    try {
      const ordered = quiz.questions.map((question) => answers[question.id]);
      setResult(await submitQuiz(quiz.id, ordered));
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <section>
      <div className="page-head">
        <div>
          <span className="eyebrow">PRACTICE</span>
          <h1><Brain size={24} /> Quizzes</h1>
          <p>Generate five questions. Python, React, SQL, photosynthesis, Newton, recursion, databases, and Git have subject quizzes. Any other topic gets a study-skills check.</p>
        </div>
      </div>
      <form className="panel row-actions" onSubmit={generate}>
        <input
          value={topic}
          onChange={(event) => setTopic(event.target.value)}
          placeholder="Topic"
          required
          style={{ flex: 1, border: "1px solid #e4e4ee", borderRadius: 8, padding: "12px" }}
        />
        <button className="primary-button" disabled={loading} type="submit">Generate quiz</button>
      </form>
      {error && <p className="banner">{error}</p>}
      {quiz && !result && (
        <form className="quiz-list" onSubmit={finish} style={{ marginTop: 16 }}>
          {quiz.questions.map((question, index) => (
            <div className="quiz-card" key={question.id}>
              <h3>{index + 1}. {question.question}</h3>
              <div className="choice-list" style={{ display: "grid" }}>
                {question.options.map((option, optionIndex) => (
                  <label key={option} className={`choice ${answers[question.id] === optionIndex ? "selected" : ""}`}>
                    <input
                      type="radio"
                      name={`q-${question.id}`}
                      checked={answers[question.id] === optionIndex}
                      onChange={() => setAnswers({ ...answers, [question.id]: optionIndex })}
                    />
                    {option}
                  </label>
                ))}
              </div>
            </div>
          ))}
          <button className="primary-button" type="submit" disabled={loading}>Submit answers</button>
        </form>
      )}
      {result && (
        <div className="panel" style={{ marginTop: 16 }}>
          <p className="eyebrow">{result.topic}</p>
          <div className="score-pill">{result.score}/{result.total}</div>
          <p>{result.percent}% correct. This score is included in your quiz average.</p>
          <div className="quiz-list">
            {result.review.map((item) => (
              <div className="review-card" key={item.question}>
                <strong>{item.question}</strong>
                <p className="muted">Your answer: {item.chosen}</p>
                <p className={item.is_correct ? "banner ok" : "banner"}>
                  {item.is_correct ? "Correct" : `Answer: ${item.correct}`}
                </p>
              </div>
            ))}
          </div>
        </div>
      )}
    </section>
  );
}

function SettingsPage({ student, onLogout }) {
  return (
    <section>
      <div className="page-head">
        <div>
          <span className="eyebrow">ACCOUNT</span>
          <h1>Settings</h1>
          <p>This browser keeps your login until you sign out.</p>
        </div>
      </div>
      <div className="settings-grid">
        <div className="settings-card">
          <span>Name</span>
          <strong>{student.full_name}</strong>
        </div>
        <div className="settings-card">
          <span>Email</span>
          <strong>{student.email}</strong>
        </div>
      </div>
      <button className="primary-button" style={{ marginTop: 18 }} onClick={onLogout}>
        <LogOut size={16} /> Log out
      </button>
    </section>
  );
}

function StatCard({ icon: Icon, title, value, note }) {
  return (
    <div className="stat-card">
      <div className="stat-top">
        <span>{title}</span>
        <div className="stat-icon"><Icon size={20} /></div>
      </div>
      <h2>{value}</h2>
      <small>{note}</small>
    </div>
  );
}
