
import streamlit as st
import pandas as pd
import numpy as np
import tensorflow as tf
import joblib

from pathlib import Path
from huggingface_hub import snapshot_download

from database.db_operations import (
    get_available_products,
    get_customer_interactions,
    save_recommendations,
    get_recommendation_history
)


# =====================================================
# 1. PROJECT CONFIGURATION
# =====================================================

HF_REPO_ID = "Ubaidullah14/personalized-recommendation-ann"

st.set_page_config(
    page_title="LUXE | Personalized Shopping",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="collapsed"
)


# =====================================================
# 2. LOAD ANN MODEL AND ENCODERS FROM HUGGING FACE
# =====================================================

@st.cache_resource
def load_model():

    repo_path = snapshot_download(
        repo_id=HF_REPO_ID,
        repo_type="model",
        token=st.secrets["HF_TOKEN"],
        allow_patterns=[
            "models/ann_saved_model/**",
            "models/encoders/**"
        ]
    )

    repo_path = Path(repo_path)

    model_path = repo_path / "models" / "ann_saved_model"

    user_encoder_path = (
        repo_path / "models" / "encoders" / "user_encoder.pkl"
    )

    item_encoder_path = (
        repo_path / "models" / "encoders" / "item_encoder.pkl"
    )

    model = tf.saved_model.load(str(model_path))

    user_encoder = joblib.load(user_encoder_path)
    item_encoder = joblib.load(item_encoder_path)

    user_map = {
        int(raw_id): index
        for index, raw_id in enumerate(user_encoder.classes_)
    }

    item_map = {
        int(raw_id): index
        for index, raw_id in enumerate(item_encoder.classes_)
    }

    return model, user_map, item_map


# =====================================================
# 3. LOAD PRODUCTS FROM MYSQL
# =====================================================

@st.cache_data(ttl=300)
def load_products():

    data = get_available_products()

    if data is None:
        return pd.DataFrame()

    return data


# =====================================================
# 4. LOAD PROJECT DATA
# =====================================================

try:

    model, user_map, item_map = load_model()

    products = load_products()

except Exception as error:

    st.error(f"Unable to load project data: {error}")
    st.stop()


# =====================================================
# 5. ANN RECOMMENDATION FUNCTION
# =====================================================

def recommend_products(customer_id, top_n=10):

    customer_id = int(customer_id)

    if customer_id not in user_map:
        return pd.DataFrame()

    user_id = user_map[customer_id]

    interacted = set(
        get_customer_interactions(customer_id)
    )

    candidates = products[
        ~products["itemid"].isin(interacted)
    ].copy()

    candidates["encoded_id"] = candidates["itemid"].map(item_map)

    candidates = candidates.dropna(
        subset=["encoded_id"]
    )

    if candidates.empty:
        return pd.DataFrame()

    product_ids = candidates["encoded_id"].to_numpy(
        dtype=np.int32
    )

    scores = []

    for start in range(0, len(product_ids), 4096):

        batch = product_ids[start:start + 4096]

        users = tf.constant(
            np.full(
                (len(batch), 1),
                user_id,
                dtype=np.float32
            )
        )

        items = tf.constant(
            batch.reshape(-1, 1).astype(np.float32)
        )

        prediction = model.serve([users, items])

        scores.extend(
            prediction.numpy().flatten()
        )

    candidates["preference_score"] = scores

    result = (
        candidates.sort_values(
            "preference_score",
            ascending=False
        )
        .head(top_n)
        .reset_index(drop=True)
    )

    recommendation_data = list(
        zip(
            result["itemid"],
            result["preference_score"]
        )
    )

    if not result.empty:

        save_recommendations(
            customer_id,
            recommendation_data
        )

    return result


# =====================================================
# 6. PREMIUM WEBSITE DESIGN
# =====================================================

st.markdown("""
<style>

.stApp {
    background-color: #101010;
    color: #F5F0E8;
}

header[data-testid="stHeader"] {
    background-color: #101010;
}

.block-container {
    max-width: 1200px;
    padding-top: 2rem;
}

.luxe-brand {
    font-size: 42px;
    font-weight: 800;
    letter-spacing: 8px;
    color: #D7B77A;
    text-align: center;
}

.luxe-subtitle {
    text-align: center;
    color: #A99B83;
    letter-spacing: 4px;
    font-size: 12px;
    margin-bottom: 50px;
}

.hero {
    text-align: center;
    padding: 65px 20px;
    background: linear-gradient(135deg, #22201C, #111111);
    border: 1px solid #51432F;
    border-radius: 16px;
    margin-bottom: 35px;
}

.hero h1 {
    color: #E3C58F;
    font-size: 48px;
}

.hero p {
    color: #C1B7A6;
    font-size: 17px;
}

.section-title {
    color: #D7B77A;
    font-size: 25px;
    font-weight: bold;
    margin-top: 25px;
    margin-bottom: 15px;
}

.product-card {
    background-color: #1B1B1B;
    border: 1px solid #51432F;
    border-radius: 12px;
    padding: 22px;
    margin-bottom: 15px;
}

.product-card h3 {
    color: #E3C58F;
    font-size: 19px;
}

.product-id {
    color: #F5F0E8;
    font-size: 16px;
}

.category {
    color: #A99B83;
    font-size: 14px;
}

.score {
    color: #D7B77A;
    font-size: 25px;
    font-weight: bold;
}

.available {
    color: #79C99A;
    font-size: 12px;
    font-weight: bold;
}

div.stButton > button {
    background-color: #D7B77A;
    color: #111111;
    border: none;
    border-radius: 8px;
    font-weight: bold;
    padding: 12px 25px;
}

div.stButton > button:hover {
    background-color: #F0D7A5;
    color: #111111;
}

footer {
    visibility: hidden;
}

</style>
""", unsafe_allow_html=True)


# =====================================================
# 7. WEBSITE HEADER
# =====================================================

st.markdown(
    '<div class="luxe-brand">LUXE.</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="luxe-subtitle">'
    'DISCOVER · EXPLORE · PERSONALIZE'
    '</div>',
    unsafe_allow_html=True
)


# =====================================================
# 8. HOME SECTION
# =====================================================

st.markdown("""
<div class="hero">

    <h1>Made For You.</h1>

    <p>
    Let artificial intelligence discover products
    based on your shopping behavior.
    </p>

</div>
""", unsafe_allow_html=True)


# =====================================================
# 9. CUSTOMER INPUT
# =====================================================

st.markdown(
    '<div class="section-title">YOUR PERSONAL COLLECTION</div>',
    unsafe_allow_html=True
)

st.write(
    "Enter your customer ID to generate personalized recommendations."
)

with st.form("recommendation_form"):

    customer_id = st.number_input(
        "Customer ID",
        min_value=1,
        value=8,
        step=1
    )

    top_n = st.selectbox(
        "Number of recommendations",
        options=[5, 10, 15, 20],
        index=1
    )

    submitted = st.form_submit_button(
        "✦ Discover Your Products",
        use_container_width=True
    )


# =====================================================
# 10. DISPLAY ANN RECOMMENDATIONS
# =====================================================

if submitted:

    if products.empty:

        st.warning(
            "No available products were found in the database."
        )

    else:

        with st.spinner(
            "Our AI is discovering products for you..."
        ):

            recommendations = recommend_products(
                int(customer_id),
                int(top_n)
            )

        if recommendations.empty:

            st.warning(
                "No recommendations found. "
                "The customer may not exist in the trained model "
                "or no eligible products are available."
            )

        else:

            st.success(
                f"Personalized recommendations generated "
                f"for customer {int(customer_id)}."
            )

            st.markdown(
                '<div class="section-title">'
                'Recommended For You'
                '</div>',
                unsafe_allow_html=True
            )

            st.write(
                "Products ranked by your AI predicted preference score."
            )

            st.write(
                f"**{len(recommendations)} products displayed**"
            )

            for start in range(0, len(recommendations), 2):

                columns = st.columns(2)

                for offset, column in enumerate(columns):

                    index = start + offset

                    if index >= len(recommendations):
                        continue

                    product = recommendations.iloc[index]

                    item_id = int(product["itemid"])

                    category = product["categoryid"]

                    score = float(
                        product["preference_score"]
                    )

                    if pd.notna(category):
                        category_display = int(category)
                    else:
                        category_display = "Not available"

                    with column:

                        st.markdown(
                            f"""
                            <div class="product-card">

                                <h3>✦ PRODUCT RECOMMENDATION</h3>

                                <div class="available">
                                    ● AVAILABLE
                                </div>

                                <div class="product-id">
                                    <b>Product #{item_id}</b>
                                </div>

                                <div class="category">
                                    Category ID: {category_display}
                                </div>

                                <br>

                                <div class="score">
                                    {score:.4f}
                                </div>

                                <div class="category">
                                    Predicted Preference Score
                                </div>

                            </div>
                            """,
                            unsafe_allow_html=True
                        )


# =====================================================
# 11. RECOMMENDATION HISTORY
# =====================================================

st.markdown("---")

st.markdown(
    '<div class="section-title">'
    'YOUR RECOMMENDATION HISTORY'
    '</div>',
    unsafe_allow_html=True
)

st.write(
    "View products previously recommended to you."
)

history_customer_id = st.number_input(
    "Customer ID for history",
    min_value=1,
    value=8,
    step=1,
    key="history_customer_id"
)

if st.button(
    "View Recommendation History",
    use_container_width=True
):

    with st.spinner("Loading recommendation history..."):

        history = get_recommendation_history(
            int(history_customer_id),
            limit=20
        )

    if history.empty:

        st.info(
            "No recommendation history found for this customer."
        )

    else:

        st.success(
            f"Found {len(history)} saved recommendation records."
        )

        history["recommendation_score"] = (
            history["recommendation_score"].round(4)
        )

        st.dataframe(
            history,
            use_container_width=True,
            hide_index=True
        )


# =====================================================
# 12. ABOUT SECTION
# =====================================================

st.markdown("---")

st.markdown(
    '<div class="section-title">ABOUT LUXE</div>',
    unsafe_allow_html=True
)

st.write("""
LUXE is an AI-powered personalized product recommendation system.

The system uses an Artificial Neural Network (ANN) to estimate
customer preferences from historical shopping interactions.

### Technologies Used

- Python
- TensorFlow and Keras
- Artificial Neural Networks
- MySQL Database
- Streamlit
- Pandas and NumPy
- Hugging Face Hub

### How It Works

1. The customer enters their ID.
2. MySQL retrieves the customer's interaction history.
3. Available products are retrieved from MySQL.
4. The ANN predicts product preference scores.
5. Previously interacted products are excluded.
6. Recommendations are saved in MySQL.
7. The website displays personalized products and recommendation history.
""")

st.markdown("---")

st.markdown(
    "<p style='text-align:center;color:#A99B83;'>"
    "LUXE · AI PERSONALIZED SHOPPING"
    "</p>",
    unsafe_allow_html=True
)
