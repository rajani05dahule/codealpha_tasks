import json
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from utils.preprocessing import preprocess_text


class FAQChatbot:

    def __init__(self):

        # ---------------- LOAD DATASET ----------------

        self.dataset_path = (
            Path(__file__).parent / "data" / "faq_dataset.json"
        )

        # Check whether dataset exists
        if not self.dataset_path.exists():
            raise FileNotFoundError(
                f"FAQ dataset not found: {self.dataset_path}"
            )

        # Load JSON dataset
        try:
            with open(self.dataset_path, "r", encoding="utf-8") as file:
                data = json.load(file)

        except json.JSONDecodeError as error:
            raise ValueError(
                "The FAQ dataset contains invalid JSON."
            ) from error

        # Validate dataset structure
        if not isinstance(data, dict) or "faqs" not in data:
            raise ValueError(
                "Invalid dataset format. Expected a 'faqs' list."
            )

        if not isinstance(data["faqs"], list) or not data["faqs"]:
            raise ValueError(
                "The FAQ dataset is empty or invalid."
            )

        self.faqs = data["faqs"]

        # Validate individual FAQ entries
        for index, faq in enumerate(self.faqs):

            if not isinstance(faq, dict):
                raise ValueError(
                    f"FAQ entry {index + 1} must be an object."
                )

            if not all(key in faq for key in ["question", "answer", "category"]):
                raise ValueError(
                    f"FAQ entry {index + 1} is missing required fields."
                )

            if not all(
                isinstance(faq[key], str) and faq[key].strip()
                for key in ["question", "answer", "category"]
            ):
                raise ValueError(
                    f"FAQ entry {index + 1} contains empty or invalid values."
                )

        # ---------------- PREPARE QUESTIONS ----------------

        self.questions = [
            faq["question"] for faq in self.faqs
        ]

        # ---------------- TF-IDF VECTORIZATION ----------------

        self.vectorizer = TfidfVectorizer(
            tokenizer=preprocess_text,
            token_pattern=None
        )

        self.question_vectors = self.vectorizer.fit_transform(
            self.questions
        )

        # Minimum similarity threshold
        self.threshold = 0.20

        print("FAQ Chatbot initialized successfully!")
        print(f"Total FAQs loaded: {len(self.faqs)}")

    # ---------------- GENERATE RESPONSE ----------------

    def get_response(self, user_question):

        try:

            # Check empty input
            if not isinstance(user_question, str) or not user_question.strip():
                return "Please enter a valid question."

            # Convert user question into TF-IDF vector
            user_vector = self.vectorizer.transform(
                [user_question]
            )

            # Calculate cosine similarity
            similarity_scores = cosine_similarity(
                user_vector,
                self.question_vectors
            )

            # Find the best matching FAQ
            best_match_index = similarity_scores.argmax()

            best_score = similarity_scores[0, best_match_index]

            # Debug information
            print("\nUser Question:", user_question)
            print("Matched FAQ:", self.questions[best_match_index])
            print("Similarity Score:", round(float(best_score), 3))

            # Check similarity threshold
            if best_score < self.threshold:
                return (
                    "Sorry, I couldn't find a relevant answer. "
                    "Please try another question."
                )

            # Return matching answer
            matched_faq = self.faqs[best_match_index]

            return matched_faq["answer"]

        except Exception as error:

            print("Chatbot Error:", error)

            return (
                "Sorry, something went wrong while processing "
                "your question. Please try again."
            )