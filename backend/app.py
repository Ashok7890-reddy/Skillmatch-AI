"""
SkillMatch AI - Main Application Entry Point
"""
from flask import Flask
from flask_cors import CORS

def create_app():
    """Application factory pattern"""
    app = Flask(__name__)
    
    # Enable CORS for frontend communication
    CORS(app)
    
    # Configuration
    app.config['SECRET_KEY'] = 'dev-secret-key-change-in-production'
    app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
    
    # Register blueprints
    from api.documents import documents_bp
    from api.matching import matching_bp
    from api.jobs import jobs_bp
    from api.analytics import analytics_bp
    from api.export import export_bp
    
    app.register_blueprint(documents_bp, url_prefix='/api/documents')
    app.register_blueprint(matching_bp, url_prefix='/api/match')
    app.register_blueprint(jobs_bp, url_prefix='/api/jobs')
    app.register_blueprint(analytics_bp, url_prefix='/api/analytics')
    app.register_blueprint(export_bp, url_prefix='/api/export')
    
    @app.route('/')
    def index():
        return {'message': 'SkillMatch AI API', 'status': 'running'}
    
    @app.route('/health')
    def health():
        return {'status': 'healthy'}
    
    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, host='0.0.0.0', port=5000)
