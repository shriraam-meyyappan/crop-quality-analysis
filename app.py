from flask import Flask, request, jsonify
from werkzeug.exceptions import BadRequest, InternalServerError
import vision

app = Flask(__name__)

@app.route('/', methods=['GET', 'POST'])
@app.route('/analyze-image', methods=['GET', 'POST'])
def analyze_image():
    if request.method == 'GET':
        return jsonify({
            "message": "Welcome to the Crop Quality Analysis API!",
            "instructions": "Send a POST request to this endpoint with a multipart/form-data payload containing an 'image' file.",
            "endpoint_details": {
                "methods_allowed": ["GET", "POST"],
                "expected_input_for_post": "File payload with key 'image'"
            }
        })

    # Handle POST request
    try:
        if 'image' not in request.files:
            raise BadRequest("No image file provided. Please upload an image using the 'image' field.")
            
        file = request.files['image']
        if file.filename == '':
            raise BadRequest("No selected image file.")
            
        # Pillow can open directly from the werkzeug FileStorage object
        result = vision.analyze_crop_image(file)
        
        return jsonify({
            "status": "success",
            "data": result
        })
    except ImportError as e:
        return jsonify({"error": f"Dependency error: {str(e)}"}), 500
    except ValueError as e:
        return jsonify({"error": f"Configuration error: {str(e)}"}), 500
    except BadRequest as e:
        return jsonify({"error": str(e.description)}), 400
    except Exception as e:
        return jsonify({"error": f"An unexpected error occurred: {str(e)}"}), 500

if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description="Crop Quality Analysis API")
    parser.add_argument('mode', nargs='?', choices=['api'], help="Run in API mode to show Postman instructions")
    parser.add_argument('--port', type=int, default=5001, help="Port for the API server")
    args = parser.parse_args()
    
    if args.mode == 'api':
        print("\n" + "="*50)
        print("  AGRITECH INSIGHTS API - STARTING API MODE")
        print("="*50)
        print(f"  ENDPOINT URL:  http://localhost:{args.port}/analyze-image")
        print("  METHOD:        POST (multipart/form-data)")
        print("  FIELD NAME:    'image'")
        print("  POSTMAN:       Paste the URL above into Postman to test.")
        print("="*50 + "\n")
    
    app.run(port=args.port)
