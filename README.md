# Cab Portal

this is a simple college project for booking cabs between cities. 

## Features
- u can onboard new city
- u can register new cab
- u can book cabs
- it calculates total demand and idle times for cabs

## Setup
1. install all dependencies
```
pip install flask
pip install flask_sqlalchemy
```
2. run the app
```
python app.py
```
3. go to `http://127.0.0.1:5000`

## Files
- `app.py`: main flask application and all api routes
- `portal.py`: backend logic for cab assignment
- `models.py`: cab and city classes
- `database.py`: sql alchemy tables
- `templates/`: has the html files
- `static/`: has the css
