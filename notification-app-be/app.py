from flask import Flask, jsonify, request
from datetime import datetime
from database import init_db, get_notifications, get_students, create_notification
from notification_service import send_email_notification, send_inapp_notification
import json

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///notifications.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize database
init_db(app)

@app.route('/api/notifications', methods=['GET'])
def list_notifications():
    """
    Get notifications for a student.
    Supports pagination and filtering by type.
    """
    student_id = request.args.get('student_id')
    notification_type = request.args.get('type')
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    
    notifications = get_notifications(student_id, notification_type, page, per_page)
    
    return jsonify({
        "notifications": notifications,
        "page": page,
        "per_page": per_page
    }), 200

@app.route('/api/notifications/priority', methods=['GET'])
def get_priority_notifications():
    """
    Get priority inbox - top 10 most important unread notifications.
    Uses efficient queries with indexes on type and read status.
    """
    student_id = request.args.get('student_id')
    
    # Priority order: Result > Event > Placement > CSX Hiring
    priority_order = {
        'Result': 1,
        'Event': 2,
        'Placement': 3,
        'CSX Hiring': 4
    }
    
    notifications = get_notifications(
        student_id, 
        limit=10, 
        unread_only=True
    )
    
    # Sort by priority
    sorted_notifs = sorted(
        notifications,
        key=lambda x: (priority_order.get(x.get('Type'), 99), x.get('Timestamp'))
    )
    
    return jsonify({
        "priority_notifications": sorted_notifs[:10]
    }), 200

@app.route('/api/notifications/create', methods=['POST'])
def create_new_notification():
    """Create a new notification"""
    data = request.json
    
    notification = {
        'id': data.get('id'),
        'student_id': data.get('student_id'),
        'type': data.get('type'),
        'message': data.get('message'),
        'timestamp': datetime.now().isoformat()
    }
    
    # Store in database
    create_notification(notification)
    
    # Send email and in-app notifications
    student = get_students(notification['student_id'])
    if student:
        send_email_notification(student.get('email'), data.get('message'))
        send_inapp_notification(notification)
    
    return jsonify({
        "status": "success",
        "notification": notification
    }), 201

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({"status": "healthy"}), 200

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5001)
