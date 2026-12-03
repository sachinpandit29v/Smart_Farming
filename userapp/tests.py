from unittest.mock import patch

from django.template.loader import get_template
from django.test import RequestFactory, SimpleTestCase, TestCase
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


class UserAdminConfigurationTests(SimpleTestCase):
    def test_admin_login_uses_configured_credentials(self):
        credentials = {
            "ADMIN_LOGIN_EMAIL": "admin@example.com",
            "ADMIN_LOGIN_PASSWORD": "configured-password",
        }
        with patch.dict("os.environ", credentials):
            response = self.client.post(reverse("user_admin"), {
                "admin_email": "admin@example.com",
                "admin_password": "configured-password",
            })

        self.assertRedirects(
            response,
            reverse("admin_dashboard"),
            fetch_redirect_response=False,
        )

    def test_admin_login_rejects_default_credentials_when_unconfigured(self):
        credentials = {
            "ADMIN_LOGIN_EMAIL": "",
            "ADMIN_LOGIN_PASSWORD": "",
        }
        with patch.dict("os.environ", credentials):
            response = self.client.post(reverse("user_admin"), {
                "admin_email": "admin@gmail.com",
                "admin_password": "admin",
            })

        self.assertRedirects(
            response,
            reverse("user_admin"),
            fetch_redirect_response=False,
        )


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
                    self.assertEqual('class="fixed-top bg-dark shadow-sm"' in html, user_id is None)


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

    def test_dashboard_shows_user_and_farming_actions(self):
        response = self.client.get(reverse("user_dashboard"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Old Name")
        self.assertContains(response, "Crop Prediction")
        self.assertContains(response, "Fertilizer Recommendation")
        self.assertContains(response, "Disease Detection")
        self.assertContains(response, "75%")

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
        self.assertNotIn("<i", sidebar)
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
