from flask import Flask
from flask_cors import CORS

from app.routes import api

app = Flask(__name__)
CORS(api)
app.register_blueprint(api)

if __name__ == "__main__":
    app.run(debug=True, port=5001)
