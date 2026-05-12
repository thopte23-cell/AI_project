# 📚 AI-Powered Study Planner for Class 9 Students

A beginner-friendly, full-featured Study Planner built with **Python + Streamlit + Gemini AI**.

---

## 🚀 Features

| Feature | Description |
|---|---|
| 🏠 Home Dashboard | Metrics overview + upcoming deadlines |
| 📅 Smart Study Planner | Auto-generates daily schedule with priority logic |
| 🤖 AI Chatbot | Chat with Gemini AI for study advice |
| ⏱️ Pomodoro Timer | 25-min focus + 5-min break timer |
| 📊 Progress Dashboard | Charts for hours, streaks, task completion |
| 📖 Study Material | AI generates MCQs, flashcards, revision notes |
| 📝 Homework Tracker | Track tasks, deadlines, and class notes |
| ➕ Add Data | Add subjects, log sessions, add students |

---

## 🛠️ Setup Instructions

### Step 1 — Install dependencies
```bash
pip install -r requirements.txt
```

### Step 2 — Place your CSV files in the same folder
Make sure these files are in the same directory as `study_planner.py`:
- `students.csv`
- `subjects.csv`
- `tasks.csv`
- `notes.csv`
- `study_sessions.csv`

### Step 3 — Get a free Gemini API Key
1. Go to → https://aistudio.google.com/
2. Click "Get API Key" → Create key
3. Copy the key

### Step 4 — Run the app
```bash
streamlit run study_planner.py
```

### Step 5 — Paste your Gemini API key
Enter it in the **sidebar** under 🔑 Gemini API Key.

---

## 📁 CSV File Structure

**students.csv**
```
student_id, name, class, daily_study_hours
```

**subjects.csv**
```
student_id, subject, chapter, difficulty, weak
```

**tasks.csv**
```
student_id, task, deadline, status
```

**notes.csv**
```
student_id, subject, notes
```

**study_sessions.csv**
```
student_id, date, subject, hours
```

---

## 💡 Tips for Beginners

- Start by selecting a student from the sidebar
- Add your subjects in the **➕ Add Data** page
- Use **📅 Study Planner** to get your daily schedule
- Chat with the **🤖 AI Chatbot** for study tips
- Log sessions daily to track your progress 📈
