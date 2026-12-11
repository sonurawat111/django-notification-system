# Django Notification System

A full-stack notification management system built using **Django REST Framework, React.js, and PostgreSQL**. It allows users to manage notification triggers, templates, channels, and notification logs through a web dashboard.

## Live Application

- **Frontend:** https://django-notification-system.vercel.app/
- **Backend:** https://django-notification-system.onrender.com
- **GitHub Repository:** https://github.com/sonurawat111/django-notification-system

## Features

### Authentication
- User Login and Logout
- Token-based authentication
- Automatic notification triggering on login and logout

### Notification Channels
- WhatsApp notifications using WhatsApp Cloud API
- Email notifications using Brevo
- Browser Web Push notifications using OneSignal

### Trigger Management
- Manage notification triggers
- Enable or disable triggers
- Configure notification events

### Template Management
- Separate templates for Login and Logout events
- WhatsApp, Email, and Web Push templates
- Enable or disable individual notification channels
- Edit and save notification templates

### Test Notifications
- Send test notifications from the dashboard
- Verify notification delivery

### Notification Logs
- Track notification activity
- View notification status and delivery details
- Monitor notification history

## Technology Stack

| Component | Technology |
|---|---|
| Backend | Python, Django |
| API | Django REST Framework |
| Frontend | React.js |
| Database | PostgreSQL |
| HTTP Client | Axios |
| Email | Brevo |
| WhatsApp | WhatsApp Cloud API |
| Web Push | OneSignal |
| Backend Hosting | Render |
| Frontend Hosting | Vercel |

## Project Structure

```text
django-notification-system/
│
├── accounts/
│   ├── views.py
│   ├── urls.py
│   └── models.py
│
├── notifications/
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   └── services.py
│
├── config/
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
│
├── frontend/
│   ├── src/
│   ├── public/
│   └── package.json
│
├── manage.py
├── requirements.txt
└── .env.example
```

## Local Installation

### 1. Clone Repository

```bash
git clone https://github.com/sonurawat111/django-notification-system.git

cd django-notification-system
```

### 2. Create Virtual Environment

```bash
python -m venv venv
```

Activate on Windows:

```bash
venv\Scripts\activate
```

### 3. Install Backend Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root and configure your own credentials.

```env
SECRET_KEY=your_django_secret_key
DEBUG=True

WHATSAPP_ACCESS_TOKEN=your_whatsapp_access_token
WHATSAPP_PHONE_NUMBER_ID=your_whatsapp_phone_number_id
WHATSAPP_API_VERSION=your_whatsapp_api_version

BREVO_API_KEY=your_brevo_api_key
BREVO_FROM_EMAIL=your_verified_sender_email

ONESIGNAL_APP_ID=your_onesignal_app_id
ONESIGNAL_REST_API_KEY=your_onesignal_rest_api_key
```

**Important:** Never commit `.env` or real API credentials to GitHub.

### 5. Run Database Migrations

```bash
python manage.py migrate
```

### 6. Start Django Backend

```bash
python manage.py runserver
```

Backend runs at:

`http://127.0.0.1:8000/`

### 7. Start React Frontend

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Frontend runs at the Vite development URL displayed in the terminal.

## Deployment

| Service | Platform |
|---|---|
| React Frontend | Vercel |
| Django Backend | Render |
| Production Database | PostgreSQL |

Production environment variables and API credentials are configured through the hosting provider's environment settings.

## Security

- Sensitive credentials are stored in environment variables.
- `.env` is excluded from Git.
- Token-based API authentication is used.
- CORS is configured for the frontend origin.
- Production configuration uses `DEBUG=False`.

## Author

**Sonu Rawat**  
Python Developer

GitHub: https://github.com/sonurawat111

LinkedIn: https://linkedin.com/in/sonu-rawat

---

*Developed as a full-stack Django Notification System assignment.*