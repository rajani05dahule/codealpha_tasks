import pytest
from chatbot import FAQChatbot


# Create chatbot instance for testing
@pytest.fixture
def bot():
    return FAQChatbot()


# Test 1: Python question
def test_python_question(bot):
    response = bot.get_response("What is Python?")
    assert "programming language" in response.lower()


# Test 2: Artificial Intelligence question
def test_ai_question(bot):
    response = bot.get_response("What is Artificial Intelligence?")
    assert "intelligence" in response.lower()


# Test 3: Machine Learning question
def test_machine_learning_question(bot):
    response = bot.get_response("What is machine learning?")
    assert "learns patterns" in response.lower()


# Test 4: NLP question
def test_nlp_question(bot):
    response = bot.get_response("What is NLP?")
    assert "natural language processing" in response.lower()


# Test 5: Empty input
def test_empty_question(bot):
    response = bot.get_response("")
    assert response == "Please enter a valid question."


# Test 6: Unsupported question
def test_unsupported_question(bot):
    response = bot.get_response("What is the capital of India?")
    assert "couldn't find a relevant answer" in response.lower()