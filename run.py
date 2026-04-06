from app import create_app

app = create_app()

if __name__ == '__main__':
    # Debug mode is great for development
    app.run(debug=True, port=5000)