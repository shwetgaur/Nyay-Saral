from flask import Flask, request, jsonify, render_template
from nlp_core.pipeline import demystify_document
import logging

# Initialize the Flask application
app = Flask(__name__)

# Configure logging
logging.basicConfig(level=logging.INFO)

# Route to serve the main HTML page
@app.route("/")
def index():
    """Renders the main user interface."""
    return render_template("index.html")

# Route to handle the API requests for demystification
@app.route("/api/demystify", methods=["POST"])
def api_demystify():
    """
    Receives text, processes it with the NLP pipeline, and returns the result.
    """
    app.logger.info("Received API request.")
    
    # Check if the request contains JSON data
    if not request.is_json:
        app.logger.error("Request is not JSON.")
        return jsonify({"error": "Invalid request: Content-Type must be application/json"}), 400

    data = request.get_json()
    
    # Check if the 'text' key exists in the JSON data
    if "text" not in data or not data["text"].strip():
        app.logger.error("No text provided in request.")
        return jsonify({"error": "No text provided"}), 400

    text = data["text"]
    app.logger.info(f"Processing text of length: {len(text)}")
    
    try:
        # Call the main NLP function
        processed_data = demystify_document(text)
        app.logger.info("Successfully processed text.")
        return jsonify(processed_data)
    except Exception as e:
        app.logger.error(f"An error occurred during processing: {e}")
        return jsonify({"error": "An internal error occurred."}), 500

# To run the app: `flask run` in the terminal
if __name__ == "__main__":
    # Note: For production, use a proper WSGI server like Gunicorn
    app.run(host="0.0.0.0", port=5000, debug=True)