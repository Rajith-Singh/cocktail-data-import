# app.py
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
import os
from werkzeug.utils import secure_filename
from config import Config
from database import create_database
from csv_importer import CocktailCSVImporter
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
app.config.from_object(Config)

# Ensure upload folder exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

def allowed_file(filename):
    """Check if file has allowed extension"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

@app.route('/', methods=['GET', 'POST'])
def index():
    """Main upload page"""
    if request.method == 'POST':
        # Check if file was uploaded
        if 'file' not in request.files:
            flash('No file selected', 'error')
            return redirect(request.url)
        
        file = request.files['file']
        
        # Check if file is selected
        if file.filename == '':
            flash('No file selected', 'error')
            return redirect(request.url)
        
        # Check if file is CSV
        if not allowed_file(file.filename):
            flash('Only CSV files are allowed', 'error')
            return redirect(request.url)
        
        # Save the file
        filename = secure_filename(file.filename)
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(file_path)
        
        # Import CSV
        try:
            importer = CocktailCSVImporter()
            success, message = importer.import_csv(file_path)
            importer.close()
            
            if success:
                flash(message, 'success')
            else:
                flash(message, 'error')
                
        except Exception as e:
            flash(f'Import error: {str(e)}', 'error')
        
        # Remove the uploaded file
        try:
            os.remove(file_path)
        except:
            pass
        
        return redirect(url_for('index'))
    
    return render_template('index.html')

@app.route('/database/setup', methods=['GET'])
def setup_database():
    """Initialize database tables"""
    try:
        create_database()
        flash('Database setup completed successfully', 'success')
    except Exception as e:
        flash(f'Database setup failed: {str(e)}', 'error')
    
    return redirect(url_for('index'))

@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Get database statistics"""
    try:
        importer = CocktailCSVImporter()
        cursor = importer.cursor
        
        # Get counts
        cursor.execute("SELECT COUNT(*) as count FROM cocktails")
        cocktails_count = cursor.fetchone()['count']
        
        cursor.execute("SELECT COUNT(*) as count FROM tags")
        tags_count = cursor.fetchone()['count']
        
        cursor.execute("SELECT COUNT(*) as count FROM ingredients")
        ingredients_count = cursor.fetchone()['count']
        
        cursor.execute("SELECT COUNT(*) as count FROM cocktail_tags")
        cocktail_tags_count = cursor.fetchone()['count']
        
        importer.close()
        
        return jsonify({
            'cocktails': cocktails_count,
            'tags': tags_count,
            'ingredients': ingredients_count,
            'cocktail_tags': cocktail_tags_count,
            'status': 'success'
        })
        
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.errorhandler(413)
def too_large(e):
    """Handle file too large error"""
    flash('File too large. Maximum size is 16MB', 'error')
    return redirect(url_for('index'))

if __name__ == '__main__':
    # Create database on startup
    create_database()
    
    # Run the app
    app.run(debug=True, host='0.0.0.0', port=5000)