# 🤖 FAQ Chatbot

An intelligent FAQ chatbot built using Python, Natural Language Processing (NLP), and Machine Learning techniques.

The chatbot uses TF-IDF vectorization and Cosine Similarity to identify relevant questions from a predefined FAQ dataset and return appropriate answers.

## ✨ Features

- Answers frequently asked questions.
- Text preprocessing using NLTK.
- TF-IDF-based question vectorization.
- Cosine Similarity for question matching.
- Similarity threshold for unsupported questions.
- Interactive Streamlit web interface.
- Suggested questions.
- Chat history with timestamps.
- Clear Chat functionality.
- Dataset validation and error handling.
- Automated testing using Pytest.

## 🛠️ Technologies Used

- Python
- Streamlit
- NLTK
- Scikit-learn
- TF-IDF
- Cosine Similarity
- JSON
- Pytest

## 📂 Project Structure

```text
CodeAlpha_FAQChatbot/
│
├── data/
│   └── faq_dataset.json
│
├── tests/
│   └── test_chatbot.py
│
├── utils/
│   └── preprocessing.py
│
├── app.py
├── chatbot.py
├── requirements.txt
└── README.md
```

## ⚙️ Installation

### 1. Clone the repository

```bash
git clone https://github.com/rajani05dahule/codealpha_tasks.git
```

### 2. Navigate to the project folder

```bash
cd CodeAlpha_FAQChatbot
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

### 4. Activate the virtual environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 5. Install dependencies

```bash
python -m pip install -r requirements.txt
```

## 🚀 Run the Application

Start the Streamlit application:

```bash
streamlit run app.py
```

Open the local URL displayed in your terminal.

## 🧪 Run Automated Tests

Execute:

```bash
python -m pytest tests/test_chatbot.py -v
```

### Test Results

The project currently passes all six automated test cases:

- Python question
- Artificial Intelligence question
- Machine Learning question
- NLP question
- Empty input
- Unsupported question

**Latest test result: 6 passed.**

## 🧠 How It Works

1. The chatbot loads FAQ questions and answers from a JSON dataset.
2. NLTK preprocesses the text.
3. TF-IDF converts FAQ questions into numerical vectors.
4. Cosine Similarity compares the user's question with stored questions.
5. The chatbot selects the most similar FAQ.
6. A similarity threshold determines whether to return the answer or an unsupported-question message.

## 👩‍💻 Project Information

Developed as part of the CodeAlpha AI Internship.

## 📌 Future Improvements

- Improve semantic question matching.
- Expand the FAQ dataset.
- Add multilingual support.
- Improve response accuracy.
- Add more automated test cases.

## Application Screenshots

### Chatbot Home Page
![Chatbot Home Page](screenshots/chatbot-home.png)

### Chatbot Response
![Chatbot Response](screenshots/chatbot-response.png)