# 🧠 MindPrint – Personality Analyzer

## 📌 Overview

MindPrint is a **full-stack web application** that analyzes a user's personality using the **Big Five personality traits model**.
The app provides an interactive quiz experience and generates a detailed personality profile based on user responses.

---

## 🚀 Features

* 🔐 User Authentication (Login & Signup)
* 🧠 15-question Personality Quiz
* 📊 Big Five Trait Analysis:

  * Openness
  * Conscientiousness
  * Extraversion
  * Agreeableness
  * Neuroticism
* 📈 Personalized Result Dashboard
* 💾 Stores user data and results using SQLite
* 🎨 Modern UI with animations and responsive design

---

## 🛠️ Tech Stack

* **Frontend:** HTML, CSS, JavaScript
* **Backend:** Python (Flask)
* **Database:** SQLite
* **Additional:** Flask-CORS

---

## 📁 Project Structure

```bash
mindprint-project/
│── app.py
│── users.db
│── index.html
│── login.html
│── style.css
│── script.js
```

---

## ⚙️ Installation & Setup

### 1️⃣ Clone or download the project

```bash
git clone <your-repo-link>
cd mindprint-project
```

### 2️⃣ Install dependencies

```bash
pip install flask flask-cors
```

### 3️⃣ Run the application

```bash
python app.py
```

### 4️⃣ Open in browser

```bash
http://localhost:5000
```

---

## 🧪 How to Use

1. Register a new account
2. Login using your credentials
3. Start the personality quiz
4. Answer all 15 questions
5. View your personality analysis report

---

## 🧠 How It Works

* User responses are collected via the frontend
* Data is sent to the Flask backend
* A scoring algorithm calculates trait percentages
* The dominant personality trait is identified
* Results are displayed with insights, strengths, and suggestions

---

## 🔮 Future Enhancements

* 📊 Graphical charts for better visualization
* 🔒 Password encryption improvements
* 📱 Fully responsive mobile UI
* ☁️ Deployment on cloud (Render/Heroku)

---

## 👩‍💻 Author

**Srishti Setia**
B.Tech CSE Student | Aspiring Software Developer

---

## 📜 License

This project is for educational purposes only.
