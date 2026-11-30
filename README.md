# 🚀 QuickDispatch

A food-order dispatch simulator built with Python (Flask) and a JavaScript dashboard.
Orders are prioritised automatically, assigned to delivery partners, and tracked live.

## ✨ Features

- **Priority dispatch:** express orders are served first using a heap-based priority queue (`heapq`)
- **Smart partner assignment:** the nearest, least-loaded delivery partner gets the order
- **Live dashboard:** add orders, dispatch the next one, and watch stats update
- **Analytics:** late orders and average delivery time
- **Undo:** restore the previous state using snapshots (`deepcopy`)
- **Tests:** automated tests with `pytest`

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python, Flask |
| Frontend | HTML, CSS, JavaScript (`fetch` API) |
| Concepts | OOP, heapq, decorators, `map`/`filter`/`zip` |
| Testing | pytest |

## ⚙️ How to Run

1. Clone the repo
   ```bash
   git clone https://github.com/rohitgoplani45/Quick_Dispatch.git
   cd Quick_Dispatch
   ```
2. Install dependencies
   ```bash
   pip install -r requirements.txt
   ```
3. Start the app
   ```bash
   python app.py
   ```
4. Open `http://127.0.0.1:5000` in your browser

## 🧪 Run Tests

```bash
pytest tests/
```

## 📸 Screenshots

<img width="1293" height="930" alt="image" src="https://github.com/user-attachments/assets/aabe3235-f917-4108-86ce-40328e3b834b" />


## 👤 Author

**Rohit Goplani**
B.Tech CSE | Medicaps University
[LinkedIn](https://www.linkedin.com/in/rohit-goplani-6522382a9/) | [GitHub](https://github.com/rohitgoplani45)
