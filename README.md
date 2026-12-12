# Personalized Product Recommendation System Using ANN

## Project Overview

This project develops an AI-based personalized product recommendation system using an Artificial Neural Network (ANN).

The system analyzes historical customer-product interactions and predicts customer preferences to recommend relevant products.

The application uses Streamlit for its web interface and MySQL for storing customer information, products, interactions, and recommendation history.

## Features

- Personalized product recommendations using ANN.
- Customer interaction history.
- Product availability filtering.
- Predicted preference scores.
- MySQL database integration.
- Recommendation history.
- Interactive Streamlit web application.

## Technologies Used

- Python 3.11
- TensorFlow / Keras
- Artificial Neural Network (ANN)
- Streamlit
- MySQL 8.0
- Pandas
- NumPy
- Scikit-learn

## System Architecture

1. Customer enters their ID.
2. MySQL retrieves customer interaction history.
3. Available products are retrieved from the database.
4. The ANN model predicts product preference scores.
5. Previously interacted products are excluded.
6. Top-ranked recommendations are displayed.
7. Recommendations are saved in MySQL.

## Dataset

**Dataset:** Retailrocket E-commerce Dataset

The dataset contains customer events, product information, and category information.

## Project Structure

```text
Personalized_Recommendation_System/
│
├── app.py
├── .env
├── .gitignore
├── README.md
│
├── database/
│   ├── connection.py
│   ├── db_operations.py
│   ├── import_products.py
│   └── import_interactions.py
│
├── dataset/
│   ├── raw/
│   └── processed/
│
├── models/
│   ├── ann_saved_model/
│   └── encoders/
│
└── venv/
```

## Installation

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd Personalized_Recommendation_System
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure MySQL

Create a MySQL database named:

```sql
CREATE DATABASE smart_shopping_ai;
```

Configure your private `.env` file with your own database credentials.

### 6. Run the application

```bash
python -m streamlit run app.py
```

## Database Tables

The system uses four MySQL tables:

- users
- products
- user_interactions
- recommendations

## Future Improvements

- Customer registration and login.
- Product names, images, and prices.
- Improved recommendation accuracy.
- Full-catalog recommendation evaluation.
- Better cold-start recommendations.
- Recommendation performance optimization.

## Author

AI Student Project  
University of Engineering and Technology, Peshawar

## License

This project is developed for educational and academic purposes.