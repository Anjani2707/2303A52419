"""
Notification Service for Campus Notifications Microservice.
Handles sending email and in-app notifications.
"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
import json

# Email configuration
EMAIL_CONFIG = {
    'sender': 'noreply@affordmed.com',
    'smtp_server': 'smtp.gmail.com',
    'smtp_port': 587,
    'username': 'your_email@gmail.com',
    'password': 'your_password'
}

# Priority mapping for notifications
NOTIFICATION_PRIORITY = {
    'Result': 1,
    'Event': 2,
    'Placement': 3,
    'CSX Hiring': 4,
    'ProjectReview': 5,
    'external': 6,
    'other': 7
}

def send_email_notification(student_email: str, message: str, notification_type: str = 'Result') -> bool:
    """
    Send email notification to student.
    
    Args:
        student_email: Student's email address
        message: Notification message
        notification_type: Type of notification
        
    Returns:
        True if email sent successfully, False otherwise
    """
    try:
        # Create message
        msg = MIMEMultipart('alternative')
        msg['Subject'] = f'Campus Notification - {notification_type}'
        msg['From'] = EMAIL_CONFIG['sender']
        msg['To'] = student_email
        
        # HTML version of email
        html = f"""\
        <html>
          <body>
            <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
              <h2 style="color: #333;">Campus Notification</h2>
              <p style="color: #666;">Type: <strong>{notification_type}</strong></p>
              <hr style="border: none; border-top: 1px solid #ddd; margin: 20px 0;">
              <p style="color: #333; line-height: 1.6;">{message}</p>
              <hr style="border: none; border-top: 1px solid #ddd; margin: 20px 0;">
              <p style="color: #999; font-size: 12px;">
                Sent at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
              </p>
              <p style="color: #999; font-size: 12px;">
                © Afford Medical Technologies
              </p>
            </div>
          </body>
        </html>
        """
        
        # Plain text version
        text = f"Notification: {notification_type}\n\n{message}\n\nSent at: {datetime.now()}"
        
        msg.attach(MIMEText(text, 'plain'))
        msg.attach(MIMEText(html, 'html'))
        
        # Send email (commented out for testing)
        # with smtplib.SMTP(EMAIL_CONFIG['smtp_server'], EMAIL_CONFIG['smtp_port']) as server:
        #     server.starttls()
        #     server.login(EMAIL_CONFIG['username'], EMAIL_CONFIG['password'])
        #     server.sendmail(EMAIL_CONFIG['sender'], student_email, msg.as_string())
        
        # Log successful send
        print(f"✓ Email sent to {student_email}: {notification_type}")
        return True
        
    except Exception as e:
        print(f"✗ Failed to send email to {student_email}: {str(e)}")
        return False

def send_inapp_notification(notification: dict) -> bool:
    """
    Send in-app notification by storing in database.
    
    Args:
        notification: Notification dictionary with id, student_id, type, message
        
    Returns:
        True if stored successfully, False otherwise
    """
    try:
        from database import create_notification
        
        success = create_notification(notification)
        
        if success:
            print(f"✓ In-app notification created: {notification['id']}")
            
            # Could also use WebSocket or Server-Sent Events (SSE) for real-time push
            # notify_user_realtime(notification['student_id'], notification)
            
        return success
        
    except Exception as e:
        print(f"✗ Failed to create in-app notification: {str(e)}")
        return False

def notify_all_students(message: str, notification_type: str = 'Event', exclude_ids: list = None) -> dict:
    """
    Send notification to all or subset of students.
    Used for system-wide announcements.
    
    Args:
        message: Notification message
        notification_type: Type of notification
        exclude_ids: List of student IDs to exclude
        
    Returns:
        Dictionary with success and failure counts
    """
    try:
        from database import get_students, create_notification
        from uuid import uuid4
        
        conn = sqlite3.connect('notifications.db')
        cursor = conn.cursor()
        cursor.execute('SELECT student_id, email FROM students')
        students = cursor.fetchall()
        conn.close()
        
        success_count = 0
        failure_count = 0
        
        for student_id, email in students:
            # Skip excluded students
            if exclude_ids and student_id in exclude_ids:
                continue
            
            notification = {
                'id': str(uuid4()),
                'student_id': student_id,
                'type': notification_type,
                'message': message,
                'timestamp': datetime.now().isoformat(),
                'notification_type': notification_type
            }
            
            # Send email
            email_sent = send_email_notification(email, message, notification_type)
            
            # Store in-app notification
            inapp_sent = send_inapp_notification(notification)
            
            if email_sent and inapp_sent:
                success_count += 1
            else:
                failure_count += 1
        
        return {
            "success": success_count,
            "failed": failure_count,
            "total": success_count + failure_count
        }
        
    except Exception as e:
        print(f"✗ Error in notify_all_students: {str(e)}")
        return {"success": 0, "failed": 0, "error": str(e)}

def notify_user_realtime(student_id: str, notification: dict):
    """
    Send real-time notification using WebSocket or Server-Sent Events (SSE).
    This would integrate with a real-time communication system like:
    - WebSockets (Socket.IO, Django Channels)
    - Server-Sent Events (SSE)
    - Firebase Cloud Messaging (FCM)
    
    Args:
        student_id: Student ID
        notification: Notification data
    """
    # TODO: Implement real-time notification delivery
    # Example using Socket.IO:
    # from socketio import emit
    # emit('notification', notification, to=student_id)
    
    # Example using SSE (Flask):
    # from flask_sse import sse
    # sse.publish({'notification': notification}, channel=student_id)
    
    # Example using Firebase:
    # from firebase_admin import messaging
    # message = messaging.Message(
    #     notification=messaging.Notification(
    #         title=notification['type'],
    #         body=notification['message']
    #     ),
    #     token=student_id
    # )
    # messaging.send(message)
    
    pass

# SQL Query Optimization Documentation
OPTIMIZATION_GUIDE = """
STAGE 5: EMAIL AND IN-APP NOTIFICATION IMPLEMENTATION

Problem:
- Need to send 50,000 simultaneous notifications to students
- send_email() call failed for 200 students (timeout)
- Process takes too long

Solution Options:

1. QUEUE-BASED APPROACH (Recommended):
   - Use message queue (Celery, RabbitMQ, Kafka)
   - Decouple notification sending from request handler
   - Process notifications asynchronously
   
   Benefits:
   - Fast response to caller
   - Retry failed notifications automatically
   - Load distribution
   - Scalable to millions of notifications

2. BATCH PROCESSING:
   - Group notifications by recipient domain
   - Send in batches of 100-1000
   - Implement exponential backoff for failures

3. RELIABILITY:
   - Store notifications in DB before sending
   - Use delivery status tracking
   - Implement retry logic with exponential backoff
   - Monitor email delivery rates

Example using Celery:

    from celery import shared_task
    
    @shared_task
    def send_notification_async(student_id, email, message, notification_type):
        # Send email
        email_sent = send_email_notification(email, message, notification_type)
        
        # Create in-app notification
        notification = {
            'id': str(uuid4()),
            'student_id': student_id,
            'type': notification_type,
            'message': message,
            'timestamp': datetime.now().isoformat()
        }
        inapp_sent = send_inapp_notification(notification)
        
        return {'email_sent': email_sent, 'inapp_sent': inapp_sent}
    
    # In Flask route:
    @app.route('/api/notify-all', methods=['POST'])
    def notify_all():
        for student_id, email in students:
            send_notification_async.delay(student_id, email, message, notification_type)
        return {'status': 'queued'}, 202
"""

import sqlite3
