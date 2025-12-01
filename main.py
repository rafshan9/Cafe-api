from flask import Flask, jsonify, render_template, request
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import Integer, String, Boolean
import random

app = Flask(__name__)

# CREATE DB
class Base(DeclarativeBase):
    pass
# Connect to Database
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///cafes.db'
db = SQLAlchemy(model_class=Base)
db.init_app(app)


# Cafe TABLE Configuration
class Cafe(db.Model):
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(250), unique=True, nullable=False)
    map_url: Mapped[str] = mapped_column(String(500), nullable=False)
    img_url: Mapped[str] = mapped_column(String(500), nullable=False)
    location: Mapped[str] = mapped_column(String(250), nullable=False)
    seats: Mapped[str] = mapped_column(String(250), nullable=False)
    has_toilet: Mapped[bool] = mapped_column(Boolean, nullable=False)
    has_wifi: Mapped[bool] = mapped_column(Boolean, nullable=False)
    has_sockets: Mapped[bool] = mapped_column(Boolean, nullable=False)
    can_take_calls: Mapped[bool] = mapped_column(Boolean, nullable=False)
    coffee_price: Mapped[str] = mapped_column(String(250), nullable=True)

    def to_dict(self):
        return {column.name: getattr(self, column.name) for column in self.__table__.columns}


with app.app_context():
    db.create_all()


@app.route("/")
def home():
    return render_template("index.html")


# HTTP GET - Read Record
@app.route("/random")
def get_random():
    #get all cafes from db
    result = db.session.execute(db.select(Cafe))
    all_cafes = result.scalars().all()

    #pick a random one
    random_cafe = random.choice(all_cafes)

    #return as json
    return jsonify(cafe=random_cafe.to_dict())

@app.route("/all")
def get_all():
    #get all cafes from db
    result = db.session.execute(db.select(Cafe).order_by(Cafe.name))
    all_cafes = result.scalars().all()

    #convert list of objects to dictionaries
    cafes_list = [cafe.to_dict() for cafe in all_cafes]

    #return as json
    return jsonify(cafes=cafes_list)
#Find a Cafe by ID
@app.route("/cafes/<int:cafe_id>")
def get_cafe_by_id(cafe_id):
    # The <int:cafe_id> part of the route passes the number (e.g., 7) 
    # to the function as the 'cafe_id' argument.
    
    # Safely retrieve the cafe, returning a 404 error if ID is not found.
    cafe = db.get_or_404(Cafe, cafe_id)
    
    # Return the single cafe object as JSON
    return jsonify(cafe=cafe.to_dict()), 200

# HTTP POST - Create Record
@app.route("/add-cafe", methods=["POST"])
def post_new_cafe():
    try:
        new_cafe = Cafe(
            name=request.form.get("name"), 
            map_url=request.form.get("map_url"),
            img_url=request.form.get("img_url"),
            location=request.form.get("location"),
            seats=request.form.get("seats"),
            coffee_price=request.form.get("coffee_price"),
            has_toilet=request.form.get("has_toilet") == 'True',
            has_wifi=request.form.get("has_wifi") == 'True',
            has_sockets=request.form.get("has_sockets") == 'True',
            can_take_calls=request.form.get("can_take_calls") == 'True'

        )
        db.session.add(new_cafe)
        db.session.commit()

        return jsonify(response={"success": "Successfully added the new cafe record."}), 201
    except Exception as e:
        return jsonify(error={"message": f"Could not create cafe. Check required fields. Error: {e}"}), 400
    
# HTTP PUT/PATCH - Update Record
@app.route("/cafes/<int:cafe_id>", methods=["PATCH"])
def patch_cafe(cafe_id):
    new_data = request.form
    cafe_to_update = db.get_or_404(Cafe, cafe_id)

    for key, value in new_data.items():
        if hasattr(cafe_to_update, key):
            if  key in ['has_toilet', 'has_wifi', 'has_sockets','can_take_calls']:
                        setattr(cafe_to_update, key, value == "True")
            else:
                setattr(cafe_to_update, key, value)
    db.session.commit()
    return jsonify(response={"success": "Successfully updated the cafe."}), 200


# HTTP DELETE - Delete Record
@app.route("/cafes/<int:cafe_id>", methods=["DELETE"])
def delete_cafe(cafe_id):
    cafe_to_delete = db.get_or_404(Cafe, cafe_id)
    db.session.delete(cafe_to_delete)
    db.session.commit()

    return jsonify(response={"success": "Successfully deleted the cafe from the database."}), 200

if __name__ == '__main__':
    app.run(debug=True)