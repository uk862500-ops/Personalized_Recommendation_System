
USE smart_shopping_ai;

-- 1. Users table
CREATE TABLE IF NOT EXISTS users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    source_visitor_id BIGINT UNIQUE,
    email VARCHAR(255) UNIQUE,
    password_hash VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 2. Products table
CREATE TABLE IF NOT EXISTS products (
    product_id INT AUTO_INCREMENT PRIMARY KEY,
    source_item_id BIGINT UNIQUE NOT NULL,
    category_id BIGINT,
    is_available BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 3. User interactions table
CREATE TABLE IF NOT EXISTS user_interactions (
    interaction_id BIGINT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    product_id INT NOT NULL,
    event_type ENUM('view', 'addtocart', 'transaction') NOT NULL,
    transaction_id BIGINT NULL,
    interaction_time DATETIME,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (user_id) REFERENCES users(user_id),
    FOREIGN KEY (product_id) REFERENCES products(product_id),

    INDEX idx_user (user_id),
    INDEX idx_product (product_id)
);

-- 4. Recommendations table
CREATE TABLE IF NOT EXISTS recommendations (
    recommendation_id BIGINT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    product_id INT NOT NULL,
    recommendation_score FLOAT NOT NULL,
    model_version VARCHAR(50) DEFAULT 'ANN-v1',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (user_id) REFERENCES users(user_id),
    FOREIGN KEY (product_id) REFERENCES products(product_id),

    INDEX idx_recommendation_user (user_id)
);

-- Verify tables
SHOW TABLES;
