# database.py
import mysql.connector
from mysql.connector import Error
from config import Config
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def get_db_connection():
    """Create and return a database connection"""
    try:
        connection = mysql.connector.connect(
            host=Config.DB_HOST,
            user=Config.DB_USER,
            password=Config.DB_PASSWORD,
            database=Config.DB_NAME
        )
        return connection
    except Error as e:
        logger.error(f"Error connecting to MySQL: {e}")
        return None

def create_database():
    """Create database and tables if they don't exist"""
    connection = None
    cursor = None
    
    try:
        # Connect without database first
        connection = mysql.connector.connect(
            host=Config.DB_HOST,
            user=Config.DB_USER,
            password=Config.DB_PASSWORD
        )
        cursor = connection.cursor()
        
        # Create database
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {Config.DB_NAME}")
        cursor.execute(f"USE {Config.DB_NAME}")
        
        logger.info(f"Database '{Config.DB_NAME}' created/verified")
        
        # Create cocktails table (main table)
        create_cocktails_table = """
        CREATE TABLE IF NOT EXISTS cocktails (
            idDrink INT PRIMARY KEY,
            strDrink VARCHAR(255) NOT NULL,
            strDrinkAlternate VARCHAR(255),
            strTags TEXT,
            strVideo VARCHAR(500),
            strCategory VARCHAR(100),
            strIBA VARCHAR(100),
            strAlcoholic VARCHAR(50),
            strGlass VARCHAR(100),
            strInstructions TEXT,
            strInstructionsES TEXT,
            strInstructionsDE TEXT,
            strInstructionsFR TEXT,
            strInstructionsIT TEXT,
            strInstructionsZH_HANS TEXT,
            strInstructionsZH_HANT TEXT,
            strDrinkThumb VARCHAR(500),
            strIngredient1 VARCHAR(255),
            strIngredient2 VARCHAR(255),
            strIngredient3 VARCHAR(255),
            strIngredient4 VARCHAR(255),
            strIngredient5 VARCHAR(255),
            strIngredient6 VARCHAR(255),
            strIngredient7 VARCHAR(255),
            strIngredient8 VARCHAR(255),
            strIngredient9 VARCHAR(255),
            strIngredient10 VARCHAR(255),
            strIngredient11 VARCHAR(255),
            strIngredient12 VARCHAR(255),
            strIngredient13 VARCHAR(255),
            strIngredient14 VARCHAR(255),
            strIngredient15 VARCHAR(255),
            strMeasure1 VARCHAR(255),
            strMeasure2 VARCHAR(255),
            strMeasure3 VARCHAR(255),
            strMeasure4 VARCHAR(255),
            strMeasure5 VARCHAR(255),
            strMeasure6 VARCHAR(255),
            strMeasure7 VARCHAR(255),
            strMeasure8 VARCHAR(255),
            strMeasure9 VARCHAR(255),
            strMeasure10 VARCHAR(255),
            strMeasure11 VARCHAR(255),
            strMeasure12 VARCHAR(255),
            strMeasure13 VARCHAR(255),
            strMeasure14 VARCHAR(255),
            strMeasure15 VARCHAR(255),
            strImageSource VARCHAR(500),
            strImageAttribution VARCHAR(500),
            strCreativeCommonsConfirmed VARCHAR(10),
            dateModified DATE,
            is_verified BOOLEAN DEFAULT FALSE,
            verification_status VARCHAR(20) DEFAULT 'pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
        )
        """
        
        cursor.execute(create_cocktails_table)
        logger.info("Table 'cocktails' created/verified")
        
        # Create tags table
        create_tags_table = """
        CREATE TABLE IF NOT EXISTS tags (
            id INT AUTO_INCREMENT PRIMARY KEY,
            tag_name VARCHAR(100) UNIQUE NOT NULL,
            category VARCHAR(100),
            is_active BOOLEAN DEFAULT TRUE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
        
        cursor.execute(create_tags_table)
        logger.info("Table 'tags' created/verified")
        
        # Create cocktail_tags table
        create_cocktail_tags_table = """
        CREATE TABLE IF NOT EXISTS cocktail_tags (
            id INT AUTO_INCREMENT PRIMARY KEY,
            cocktail_id INT,
            tag_id INT,
            source VARCHAR(20) DEFAULT 'original_csv',
            is_approved BOOLEAN DEFAULT TRUE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (cocktail_id) REFERENCES cocktails(idDrink) ON DELETE CASCADE,
            FOREIGN KEY (tag_id) REFERENCES tags(id) ON DELETE CASCADE
        )
        """
        
        cursor.execute(create_cocktail_tags_table)
        logger.info("Table 'cocktail_tags' created/verified")
        
        # Create ingredients table
        create_ingredients_table = """
        CREATE TABLE IF NOT EXISTS ingredients (
            id INT AUTO_INCREMENT PRIMARY KEY,
            ingredient_name VARCHAR(255) UNIQUE NOT NULL,
            ingredient_type VARCHAR(100),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
        
        cursor.execute(create_ingredients_table)
        logger.info("Table 'ingredients' created/verified")
        
        # Create cocktail_ingredients table
        create_cocktail_ingredients_table = """
        CREATE TABLE IF NOT EXISTS cocktail_ingredients (
            id INT AUTO_INCREMENT PRIMARY KEY,
            cocktail_id INT,
            ingredient_id INT,
            measure VARCHAR(255),
            ingredient_order INT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (cocktail_id) REFERENCES cocktails(idDrink) ON DELETE CASCADE,
            FOREIGN KEY (ingredient_id) REFERENCES ingredients(id) ON DELETE CASCADE
        )
        """
        
        cursor.execute(create_cocktail_ingredients_table)
        logger.info("Table 'cocktail_ingredients' created/verified")
        
        # Create indexes for better performance
        indexes = [
            "CREATE INDEX IF NOT EXISTS idx_cocktails_verified ON cocktails(is_verified)",
            "CREATE INDEX IF NOT EXISTS idx_cocktails_status ON cocktails(verification_status)",
            "CREATE INDEX IF NOT EXISTS idx_cocktail_tags_cocktail ON cocktail_tags(cocktail_id)",
            "CREATE INDEX IF NOT EXISTS idx_cocktail_tags_tag ON cocktail_tags(tag_id)",
            "CREATE INDEX IF NOT EXISTS idx_cocktail_ingredients_cocktail ON cocktail_ingredients(cocktail_id)",
            "CREATE INDEX IF NOT EXISTS idx_tags_category ON tags(category)"
        ]
        
        for index_query in indexes:
            cursor.execute(index_query)
        
        logger.info("Indexes created/verified")
        connection.commit()
        
    except Error as e:
        logger.error(f"Error creating database/tables: {e}")
        if connection:
            connection.rollback()
    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()