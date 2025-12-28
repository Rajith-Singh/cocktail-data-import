# csv_importer.py
import csv
import mysql.connector
from mysql.connector import Error
from database import get_db_connection
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

class CocktailCSVImporter:
    def __init__(self):
        self.connection = get_db_connection()
        self.cursor = self.connection.cursor(dictionary=True) if self.connection else None
    
    def import_csv(self, file_path):
        """Import cocktail data from CSV file"""
        if not self.connection:
            return False, "Database connection failed"
        
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                csv_reader = csv.DictReader(file)
                total_rows = 0
                successful_rows = 0
                
                for row in csv_reader:
                    total_rows += 1
                    try:
                        # Insert cocktail
                        cocktail_id = self.insert_cocktail(row)
                        
                        if cocktail_id:
                            # Insert ingredients
                            self.insert_ingredients(cocktail_id, row)
                            
                            # Insert tags
                            self.insert_tags(cocktail_id, row)
                            
                            successful_rows += 1
                            logger.info(f"Processed cocktail: {row.get('strDrink', 'Unknown')}")
                        
                    except Exception as e:
                        logger.error(f"Error processing row {total_rows}: {e}")
                        continue
                
                self.connection.commit()
                return True, f"Successfully imported {successful_rows}/{total_rows} cocktails"
                
        except Exception as e:
            logger.error(f"Error importing CSV: {e}")
            self.connection.rollback()
            return False, f"Import failed: {str(e)}"
    
    def insert_cocktail(self, row):
        """Insert cocktail data into cocktails table"""
        try:
            # Parse date
            date_modified = None
            date_str = row.get('dateModified')
            if date_str:
                try:
                    # Try different date formats
                    for fmt in ('%m/%d/%Y', '%Y-%m-%d', '%d/%m/%Y'):
                        try:
                            date_modified = datetime.strptime(date_str, fmt).strftime('%Y-%m-%d')
                            break
                        except ValueError:
                            continue
                except:
                    date_modified = None
            
            # Prepare values
            values = (
                int(row['idDrink']),
                row['strDrink'],
                row.get('strDrinkAlternate'),
                row.get('strTags'),
                row.get('strVideo'),
                row.get('strCategory'),
                row.get('strIBA'),
                row.get('strAlcoholic'),
                row.get('strGlass'),
                row.get('strInstructions'),
                row.get('strInstructionsES'),
                row.get('strInstructionsDE'),
                row.get('strInstructionsFR'),
                row.get('strInstructionsIT'),
                row.get('strInstructionsZH-HANS'),
                row.get('strInstructionsZH-HANT'),
                row.get('strDrinkThumb'),
                # Ingredients 1-15
                row.get('strIngredient1'), row.get('strIngredient2'), row.get('strIngredient3'),
                row.get('strIngredient4'), row.get('strIngredient5'), row.get('strIngredient6'),
                row.get('strIngredient7'), row.get('strIngredient8'), row.get('strIngredient9'),
                row.get('strIngredient10'), row.get('strIngredient11'), row.get('strIngredient12'),
                row.get('strIngredient13'), row.get('strIngredient14'), row.get('strIngredient15'),
                # Measures 1-15
                row.get('strMeasure1'), row.get('strMeasure2'), row.get('strMeasure3'),
                row.get('strMeasure4'), row.get('strMeasure5'), row.get('strMeasure6'),
                row.get('strMeasure7'), row.get('strMeasure8'), row.get('strMeasure9'),
                row.get('strMeasure10'), row.get('strMeasure11'), row.get('strMeasure12'),
                row.get('strMeasure13'), row.get('strMeasure14'), row.get('strMeasure15'),
                row.get('strImageSource'),
                row.get('strImageAttribution'),
                row.get('strCreativeCommonsConfirmed'),
                date_modified
            )
            
            query = """
            INSERT INTO cocktails (
                idDrink, strDrink, strDrinkAlternate, strTags, strVideo, strCategory, 
                strIBA, strAlcoholic, strGlass, strInstructions, strInstructionsES,
                strInstructionsDE, strInstructionsFR, strInstructionsIT, 
                strInstructionsZH_HANS, strInstructionsZH_HANT, strDrinkThumb,
                strIngredient1, strIngredient2, strIngredient3, strIngredient4, 
                strIngredient5, strIngredient6, strIngredient7, strIngredient8,
                strIngredient9, strIngredient10, strIngredient11, strIngredient12,
                strIngredient13, strIngredient14, strIngredient15,
                strMeasure1, strMeasure2, strMeasure3, strMeasure4, strMeasure5,
                strMeasure6, strMeasure7, strMeasure8, strMeasure9, strMeasure10,
                strMeasure11, strMeasure12, strMeasure13, strMeasure14, strMeasure15,
                strImageSource, strImageAttribution, strCreativeCommonsConfirmed, dateModified
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, 
                      %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s,
                      %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s,
                      %s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE
                strDrink = VALUES(strDrink),
                strTags = VALUES(strTags),
                strCategory = VALUES(strCategory),
                strAlcoholic = VALUES(strAlcoholic),
                strInstructions = VALUES(strInstructions),
                dateModified = VALUES(dateModified)
            """
            
            self.cursor.execute(query, values)
            return int(row['idDrink'])
            
        except Exception as e:
            logger.error(f"Error inserting cocktail {row.get('strDrink')}: {e}")
            return None
    
    def insert_ingredients(self, cocktail_id, row):
        """Insert ingredients and their measures"""
        try:
            for i in range(1, 16):
                ingredient_key = f'strIngredient{i}'
                measure_key = f'strMeasure{i}'
                
                ingredient = row.get(ingredient_key)
                measure = row.get(measure_key)
                
                if ingredient and ingredient.strip():
                    # Clean ingredient name
                    ingredient = ingredient.strip()
                    
                    # Insert or get ingredient
                    ingredient_query = """
                    INSERT INTO ingredients (ingredient_name) 
                    VALUES (%s)
                    ON DUPLICATE KEY UPDATE id=LAST_INSERT_ID(id)
                    """
                    
                    self.cursor.execute(ingredient_query, (ingredient,))
                    ingredient_id = self.cursor.lastrowid
                    
                    # Insert cocktail-ingredient relationship
                    ci_query = """
                    INSERT INTO cocktail_ingredients 
                    (cocktail_id, ingredient_id, measure, ingredient_order)
                    VALUES (%s, %s, %s, %s)
                    ON DUPLICATE KEY UPDATE 
                    measure = VALUES(measure)
                    """
                    
                    self.cursor.execute(ci_query, (cocktail_id, ingredient_id, measure, i))
                    
        except Exception as e:
            logger.error(f"Error inserting ingredients for cocktail {cocktail_id}: {e}")
            raise
    
    def insert_tags(self, cocktail_id, row):
        """Insert tags from strTags column"""
        try:
            tags_str = row.get('strTags')
            
            if not tags_str or not tags_str.strip():
                return
            
            # Split tags by comma and clean
            tags = [tag.strip() for tag in tags_str.split(',') if tag.strip()]
            
            for tag in tags:
                # Insert or get tag
                tag_query = """
                INSERT INTO tags (tag_name) 
                VALUES (%s)
                ON DUPLICATE KEY UPDATE id=LAST_INSERT_ID(id)
                """
                
                self.cursor.execute(tag_query, (tag,))
                tag_id = self.cursor.lastrowid
                
                # Insert cocktail-tag relationship
                ct_query = """
                INSERT INTO cocktail_tags (cocktail_id, tag_id, source)
                VALUES (%s, %s, 'original_csv')
                ON DUPLICATE KEY UPDATE source = 'original_csv'
                """
                
                self.cursor.execute(ct_query, (cocktail_id, tag_id))
                
        except Exception as e:
            logger.error(f"Error inserting tags for cocktail {cocktail_id}: {e}")
            raise
    
    def close(self):
        """Close database connections"""
        if self.cursor:
            self.cursor.close()
        if self.connection:
            self.connection.close()