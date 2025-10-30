# BTP/MTP Allocation Web Application
A Streamlit-based web app to automate BTP/MTP project allocation using CGPA-based sorting and MOD-N preference allocation. The app supports both local execution and Docker deployment.

---

## 📌 Features

| Feature | Status |
|--------|--------|
| Upload input CSV dynamically | ✅ |
| Detect CGPA + Faculty columns automatically | ✅ |
| Sort by CGPA at runtime | ✅ |
| MOD-N allocation cycle | ✅ |
| Generate 2 downloadable outputs | ✅ |
| Logging + Try/Catch for errors | ✅ |
| Works with Docker and without Docker | ✅ |

---

## 📂 Input Format

- CSV must contain:
  - `Roll`, `Name`, `Email`, `CGPA` columns
  - Faculty preference columns where:
    - Column name = faculty short-code (e.g., ABM, AE…)
    - Cell value = preference rank **1..N**

Example:

| Roll | Name | CGPA | ABM | AE | … |
|------|------|------|-----|----|---|
| 1 | John | 9.2 | 1 | 3 | … |
| 2 | Jane | 8.9 | 2 | 1 | … |

> All columns after CGPA are treated as faculty preferences.

---

## 🧠 Allocation Logic

1️⃣ Detect number of faculties dynamically  
2️⃣ Sort students by descending CGPA  
3️⃣ For student index `i`:  
