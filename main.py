from flask import Flask

from app.routes import api, pages

app = Flask(__name__)
app.register_blueprint(pages)
app.register_blueprint(api)

if __name__ == "__main__":
    app.run(debug=True, port=5001)
