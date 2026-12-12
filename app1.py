from flask import Flask, request, make_response, jsonify, session
from flask_migrate import Migrate
from flask_restful import Api, Resource

from models import User, db
from schemas import UserSchema


app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///auth.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = 'some-super-secret-key'

db.init_app(app)
migrate = Migrate(app, db)
api = Api(app)

@app.before_request
def check_if_login():
    # allow login and home without session for the first request
    if request.endpoint == 'login' or request.endpoint == '':
        return

    # Allow new user registration without session
    if request.endpoint == 'users' and request.method == 'POST':
        return

    # Require session for all other requests/ endpoints
    if not session.get('user_id'):
        return make_response(jsonify({'error': 'Unauthorized'}), 401)




user_schema = UserSchema()
users_schema = UserSchema(many=True)    

# Resources

class Home(Resource):
    def get(self):
        return make_response(jsonify({'message': 'Welcome to the User API'}), 200)

class Users(Resource):
    def get(self):
       
        users = User.query.all()
        
        if not users:
            return make_response(jsonify({'message': 'No users found'}), 404)
        
        return make_response(jsonify(users_schema.dump(users)), 200)
        

    def post(self):
        data = request.get_json()
        new_user = User(
            username=data['username'], 
            email=data['email']
            )
        db.session.add(new_user)
        db.session.commit()
        return make_response(jsonify(user_schema.dump(new_user)), 201)



class Login(Resource):
    def post(self):
        data = request.get_json()

        if not data:
            return make_response(jsonify({
                'message': 'Request body is required'
            }), 400)

        username = data.get('username')
        email = data.get('email')

        if not username or not email:
            return make_response(jsonify({
                'message': 'Username and email are required'
            }), 400)

        user = User.query.filter_by(username=username).first()

        if not user:
            return make_response(jsonify({
                'message': 'User not found'
            }), 404)

        if user.email != email:
            return make_response(jsonify({
                'message': 'Invalid email'
            }), 401)

        session.clear()
        session['user_id'] = user.id

        return make_response(jsonify({
            'message': 'Login successful',
            'user': user_schema.dump(user)
        }), 200)

class Logout(Resource):
    def delete(self):
        session.clear()

        return make_response(jsonify({
            'message': 'Logout successful'
        }), 200)
    
class UserById(Resource):
    def get(self, user_id):
        user = User.query.filter_by(id=user_id).first() 
        
        if not user:
            return make_response(jsonify({'message': 'User not found'}), 404)
        
        return make_response(jsonify(user_schema.dump(user)), 200)

class UserByusername(Resource):
    def get(self, username):
        user = User.query.filter_by(username=username).first()
        
        if not user:
            return make_response(jsonify({'message': 'User not found'}), 404)
        
        return make_response(jsonify(user_schema.dump(user)), 200)

class Me(Resource):
    def get(self):



        if 'user_id' not in session:
            return make_response(jsonify({'message': 'Not logged in'}), 401)
        
        user = User.query.filter_by(id=session['user_id']).first()
        
        if not user:
            return make_response(jsonify({'message': 'User not found'}), 404)
        
        return make_response(jsonify(user_schema.dump(user)), 200)

api.add_resource(Home, '/', '/home', endpoint='home')
api.add_resource(Users, '/users', endpoint='users')
api.add_resource(UserById, '/users/<int:user_id>')
api.add_resource(Login, '/login', endpoint='login')
api.add_resource(Logout, '/logout', endpoint='logout')
api.add_resource(Me, '/me')

if __name__ == '__main__':
    app.run(debug=True, port=5555)
