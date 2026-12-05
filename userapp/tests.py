from unittest.mock import patch

from django.contrib import messages
from django.contrib.messages.storage.base import Message
from django.template.loader import get_template
from django.test import RequestFactory, SimpleTestCase, TestCase, override_settings
from django.urls import resolve, reverse
from userapp.models import UserDetails, UserFeedbackModels


USER_TEMPLATES = (
    "user/about.html",
    "user/admin.html",
    "user/contact.html",
    "user/crop-prediction.html",
    "user/disease-detection.html",
    "user/fertilizer-recommendation.html",
    "user/otp.html",
    "user/profile.html",
    "user/register.html",
    "user/user-dashboard.html",
    "user/user-feedback.html",
    "user/user-forgotpwd.html",
    "user/user-index.html",
    "user/user-login.html",
)


@override_settings(SESSION_ENGINE="django.contrib.sessions.backends.signed_cookies")
class UserAdminConfigurationTests(SimpleTestCase):
    def test_admin_login_uses_configured_credentials(self):
        credentials = {
            "ADMIN_LOGIN_EMAIL": "admin@example.com",
            "ADMIN_LOGIN_PASSWORD": "configured-password",
        }
        with patch.dict("os.environ", credentials):
            response = self.client.post(reverse("user_admin"), {
                "admin_email": " ADMIN@EXAMPLE.COM ",
                "admin_password": "configured-password",
            })

        self.assertRedirects(
            response,
            reverse("admin_dashboard"),
            fetch_redirect_response=False,
        )
        self.assertTrue(self.client.session["admin_authenticated"])

    def test_admin_login_rejects_default_credentials_when_unconfigured(self):
        credentials = {
            "ADMIN_LOGIN_EMAIL": "",
            "ADMIN_LOGIN_PASSWORD": "",
        }
        with patch.dict("os.environ", credentials):
            response = self.client.post(
                reverse("user_admin"),
                {
                    "admin_email": "admin@gmail.com",
                    "admin_password": "admin",
                },
                follow=True,
            )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Admin login is not configured")
        self.assertContains(response, 'class="alert alert-danger alert-dismissible')

    def test_admin_login_shows_notification_for_incorrect_credentials(self):
        credentials = {
            "ADMIN_LOGIN_EMAIL": "admin@example.com",
            "ADMIN_LOGIN_PASSWORD": "configured-password",
        }
        with patch.dict("os.environ", credentials):
            response = self.client.post(
                reverse("user_admin"),
                {"admin_email": "admin@example.com", "admin_password": "wrong"},
                follow=True,
            )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Login credentials were incorrect.")
        self.assertContains(response, 'class="alert alert-danger alert-dismissible')

    def test_admin_login_reports_missing_configuration(self):
        credentials = {
            "ADMIN_LOGIN_EMAIL": "",
            "ADMIN_LOGIN_PASSWORD": "",
        }
        with patch.dict("os.environ", credentials):
            response = self.client.post(
                reverse("user_admin"),
                {"admin_email": "admin@gmail.com", "admin_password": "admin"},
                follow=True,
            )

        self.assertContains(response, "Admin login is not configured")
        self.assertNotIn("admin_authenticated", self.client.session)

    def test_admin_dashboard_requires_login(self):
        response = self.client.get(reverse("admin_dashboard"))

        self.assertRedirects(
            response,
            reverse("user_admin"),
            fetch_redirect_response=False,
        )

    def test_admin_logout_clears_session_and_returns_to_login(self):
        session = self.client.session
        session["admin_authenticated"] = True
        session.save()

        response = self.client.get(reverse("adminlogout"))

        self.assertRedirects(
            response,
            reverse("user_admin"),
            fetch_redirect_response=False,
        )
        self.assertNotIn("admin_authenticated", self.client.session)


class UserTemplateInheritanceTests(SimpleTestCase):
    def test_user_pages_render_with_logged_in_and_logged_out_navigation(self):
        for template_name in USER_TEMPLATES:
            for user_id in (None, 1):
                with self.subTest(template=template_name, user_id=user_id):
                    request = RequestFactory().get("/")
                    request.session = {} if user_id is None else {"user_id": user_id}
                    request.resolver_match = resolve("/")

                    html = get_template(template_name).render({
                        "request": request,
                        "csrf_token": "test-token",
                    })

                    self.assertEqual("/userlogout/" in html, user_id is not None)
                    self.assertEqual('aria-label="Dashboard navigation"' in html, user_id is not None)
                    self.assertEqual('class="fixed-top shadow-sm"' in html, user_id is None)

    def test_flash_messages_render_with_severity_across_shared_layouts(self):
        cases = (
            ("user/user-index.html", "/", None, messages.SUCCESS, "alert-success"),
            ("user/user-login.html", "/user_login", None, messages.ERROR, "alert-danger"),
            ("user/user-dashboard.html", "/user-dashboard", 1, messages.WARNING, "alert-warning"),
            ("admin/admin-dashboard.html", "/admin-dashboard", None, messages.INFO, "alert-info"),
        )
        message_levels = {
            "SUCCESS": messages.SUCCESS,
            "WARNING": messages.WARNING,
            "ERROR": messages.ERROR,
            "INFO": messages.INFO,
        }

        for template_name, path, user_id, level, alert_class in cases:
            with self.subTest(template=template_name, level=level):
                request = RequestFactory().get(path)
                request.session = {} if user_id is None else {"user_id": user_id}
                request.resolver_match = resolve(path)
                message_text = "Alert test message"
                html = get_template(template_name).render({
                    "request": request,
                    "messages": [Message(level, message_text)],
                    "DEFAULT_MESSAGE_LEVELS": message_levels,
                    "csrf_token": "test-token",
                })

                self.assertEqual(html.count(message_text), 1)
                self.assertIn(alert_class, html)


class UserProfileAndFeedbackTests(TestCase):
    def setUp(self):
        self.user = UserDetails.objects.create(
            user_username="Old Name",
            user_email="old@example.com",
            user_contact="1234567890",
            user_password="existing-password",
        )
        session = self.client.session
        session["user_id"] = self.user.user_id
        session.save()

    def test_registration_automatically_accepts_new_user(self):
        response = self.client.post(reverse("user_register"), {
            "register_username": "New User",
            "register_email": "new@example.com",
            "register_password": "new-password",
            "register_contact": "1234567890",
        })

        self.assertRedirects(
            response,
            reverse("user_login"),
            fetch_redirect_response=False,
        )
        new_user = UserDetails.objects.get(user_email="new@example.com")
        self.assertEqual(new_user.user_status, "Accepted")

    def test_pending_user_can_log_in_without_admin_approval(self):
        pending_user = UserDetails.objects.create(
            user_username="Pending User",
            user_email="pending@example.com",
            user_password="pending-password",
            user_status="pending",
        )

        response = self.client.post(reverse("user_login"), {
            "user_email": "pending@example.com",
            "user_password": "pending-password",
        })

        self.assertRedirects(
            response,
            reverse("user_dashboard"),
            fetch_redirect_response=False,
        )
        self.assertEqual(
            self.client.session["user_id"],
            pending_user.user_id,
        )

    def test_dashboard_shows_user_and_farming_actions(self):
        response = self.client.get(reverse("user_dashboard"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Old Name")
        self.assertContains(response, "Crop Prediction")
        self.assertContains(response, "Fertilizer Recommendation")
        self.assertContains(response, "Disease Detection")
        self.assertContains(response, "Farming Tools")
        self.assertContains(response, "My Profile")
        self.assertContains(response, "Feedback")

    def test_crop_page_uses_shared_sidebar_and_selected_content(self):
        response = self.client.get(reverse("user_crop_prediction"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'aria-label="Dashboard navigation"')
        self.assertContains(response, 'aria-current="page"')
        self.assertNotContains(response, 'class="fixed-top bg-dark shadow-sm"')
        self.assertContains(response, 'name="temperature"')
        self.assertContains(response, 'class="dashboard-logout"')
        self.assertNotContains(response, "dashboard-topbar-user")
        html = response.content.decode()
        sidebar = html.split(
            '<aside class="dashboard-sidebar"', 1
        )[1].split("</aside>", 1)[0]
        navigation = sidebar.split(
            '<nav class="dashboard-nav"', 1
        )[1].split("</nav>", 1)[0]
        self.assertIn("bi-flower1", navigation)
        self.assertNotIn("Logout", navigation)

    def test_profile_update_uses_form_fields_and_keeps_blank_password(self):
        response = self.client.post(reverse("user_profile"), {
            "full_name": "Updated Name",
            "email_address": "updated@example.com",
            "contact_number": "0987654321",
            "password": "",
        })

        self.assertEqual(response.status_code, 200)
        self.user.refresh_from_db()
        self.assertEqual(self.user.user_username, "Updated Name")
        self.assertEqual(self.user.user_email, "updated@example.com")
        self.assertEqual(self.user.user_contact, "0987654321")
        self.assertEqual(self.user.user_password, "existing-password")

    @patch("userapp.views.SentimentIntensityAnalyzer")
    def test_feedback_submission_saves_sentiment(self, analyzer_class):
        analyzer_class.return_value.polarity_scores.return_value = {"compound": 0.75}

        response = self.client.post(reverse("user_feedback"), {
            "feedback": "This was a great experience.",
            "rating": "5",
        })

        self.assertEqual(response.status_code, 200)
        feedback = UserFeedbackModels.objects.get(user_details=self.user)
        self.assertEqual(feedback.star_rating, 5)
        self.assertEqual(feedback.sentiment, "very positive")
