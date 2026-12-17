import streamlit as st
from translator import translate_text, get_supported_languages

# Page configuration
st.set_page_config(
    page_title="Language Translator",
    page_icon="🌍",
    layout="centered"
)

# Application title
st.title("🌍 Language Translator")
st.write("Translate text between different languages.")

# Get supported languages
languages = get_supported_languages()

# Language selection
col1, col2 = st.columns(2)

with col1:
    source_language = st.selectbox(
        "Translate from",
        options=list(languages.keys()),
        index=0
    )

with col2:
    target_language = st.selectbox(
        "Translate to",
        options=list(languages.keys()),
        index=1
    )

# Text input
input_text = st.text_area(
    "Enter text to translate",
    height=150,
    placeholder="Type something here..."
)

# Translation button
if st.button("Translate", type="primary"):

    if not input_text.strip():
        st.warning("Please enter some text.")

    elif source_language == target_language:
        st.warning("Please select two different languages.")

    else:
        try:
            with st.spinner("Translating..."):
                translated_text = translate_text(
                    input_text,
                    languages[source_language],
                    languages[target_language]
                )

            st.success("Translation completed!")

            st.subheader("Translated Text")

            if translated_text and translated_text.strip():
                 st.text_area(
                            "Result",
                            value=translated_text,
                            height=150
                 )
            else:
                st.warning("No translation was returned. Please try again.")

        except Exception as error:
            st.error(str(error))