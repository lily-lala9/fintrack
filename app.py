from flask import Flask
from extensions import db, login_manager
from routes.budget import budget

def create_app():
    app = Flask(__name__)

    app.config['SECRET_KEY'] = '5579f93558078c4cad553aff98471047a5a457e64f486e68798b1d7f41f439ea'
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///fintrack.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'

    with app.app_context():
        from models import User, Transaction, Goal

        @login_manager.user_loader
        def load_user(user_id):
            ### return User.query.get(int(user_id))
            return db.session.get(User, int(user_id))

        db.create_all()

        from routes.auth import auth
        from routes.transactions import transactions
        from routes.goals import goals
        from routes.ai_advisor import ai_advisor

        app.register_blueprint(auth)
        app.register_blueprint(transactions)
        app.register_blueprint(goals)
        app.register_blueprint(ai_advisor)
        app.register_blueprint(budget)

    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True)