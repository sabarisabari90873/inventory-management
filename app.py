from flask import Flask, render_template
from routes.product_routes import product_bp
from routes.views_routes import view_bp
from dotenv import load_dotenv
import os

load_dotenv()
app = Flask(__name__)

app.register_blueprint(product_bp)
app.register_blueprint(view_bp)
app.secret_key=os.getenv("pass_key")
@app.route("/")
def home():
    return render_template("index.html")


if __name__ == "__main__":
    app.run(debug=True, port=8080)