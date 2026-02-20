from flask import Flask,jsonify
from db import db
from flask_migrate import Migrate
from resources.store import blp as StoreBlueprint
from resources.item import blp as ItemBlueprint
from flask_smorest import Api
from resources.tag import blp as TagBlueprint
from resources.user import blp as UserBlueprint
from datetime import timedelta

from models.blocklist import BLOCKLIST

from flask_jwt_extended import JWTManager


def create_app():
    app = Flask(__name__)
    #API Documentation (Flask Smorest)
    app.config['PROPAGATE_EXCEPTIONS'] = True
    app.config['API_TITLE'] = "Stores Rest API"
    app.config['API_VERSION'] = "v1"
    app.config['OPENAPI_VERSION'] = "3.0.3"
    app.config['OPENAPI_URL_PREFIX'] = "/"
    app.config['OPENAPI_SWAGGER_UI_PATH'] = "/docs"
    app.config['OPENAPI_SWAGGER_UI_URL'] = "https://cdn.jsdelivr.net/npm/swagger-ui-dist/"
    
    #Database
    app.config['SQLALCHEMY_DATABASE_URI'] = "mysql+pymysql://root:root@localhost/flask_database"
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    
    db.init_app(app)
    migrate = Migrate(app,db)
    api = Api(app)
    
    
    #Secret key for sharing JWT
    app.config['JWT_SECRET_KEY'] = 'jose'
    app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(minutes=5)
    app.config['JWT_REFRESH_TOKEN_EXPIRES'] = timedelta(days=2)
    
    jwt = JWTManager(app)
    
    
    
    @jwt.expired_token_loader
    def expired_token_callback(jwt_header, jwt_payload):
        return (
            jsonify({"message": "The token has expired", "error":"expired token"}),
            401,
        )
        
    @jwt.invalid_token_loader
    def invalid_token_callback(error):
        return(
            jsonify({"message": "Signature varification failed", "error": "invalid token"}),
            401,
        )
        
    @jwt.unauthorized_loader
    def missing_token_callback(error):
        return(
            jsonify({"message":"request does not contain an access token", "error": "authentication required"}),
            401,
        )
        
    @jwt.token_in_blocklist_loader
    def check_if_token_in_blocklist(jwt_header,jwt_payload):
        return jwt_payload["jti"] in BLOCKLIST
    
    @jwt.revoked_token_loader
    def revoked_token_callback(jwt_header, jwt_payload):
        return(
            jsonify({"message": "The token has been revoked", "error": "token revoked"})
        )
        
    @jwt.needs_fresh_token_loader
    def needs_fresh_token_callback(jwt_header, jwt_payload):
        return(
            jsonify({"messgae": "The token is not fresh", "error": "fresh token required"})
        )
    
    
    api.register_blueprint(StoreBlueprint)
    api.register_blueprint(ItemBlueprint)
    api.register_blueprint(TagBlueprint)
    api.register_blueprint(UserBlueprint)
    
    return app


app = create_app()

with app.app_context():
    db.create_all()  # creates missing tables

if __name__ == "__main__":
    app.run(debug=True)
    



