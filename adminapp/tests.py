from django.template.loader import get_template
from django.test import RequestFactory, SimpleTestCase, TestCase
from django.urls import Resolver404, resolve, reverse

from userapp.models import UserDetails, UserFeedbackModels


class AdminTemplateRouteTests(SimpleTestCase):
    def test_admin_navigation_logout_targets_admin_logout(self):
        request = RequestFactory().get(reverse("admin_dashboard"))
        request.resolver_match = resolve(reverse("admin_dashboard"))

        html = get_template("admin/base_admin.html").render({"request": request})

        self.assertIn('href="/adminlogout"', html)
        self.assertIn("Logout", html)
        self.assertNotIn("admin-avatar", html)
        self.assertNotIn('id="userDropdown"', html)
        self.assertNotIn("Pending Users", html)

    def test_dataset_routes_are_removed(self):
        for path in (
            "/upload-dataset",
            "/view-dataset",
            "/view-view",
            "/delete-dataset/1",
            "/admin_dataset_btn",
        ):
            with self.subTest(path=path):
                with self.assertRaises(Resolver404):
                    resolve(path)

    def test_account_approval_routes_are_removed(self):
        for path in (
            "/pending-users",
            "/accept-user/1",
            "/reject-user/1",
            "/adminrejectbtn/1",
            "/adminacceptbtn/1",
        ):
            with self.subTest(path=path):
                with self.assertRaises(Resolver404):
                    resolve(path)


class AdminFeatureViewTests(TestCase):
    def setUp(self):
        user = UserDetails.objects.create(
            user_username="Feedback User",
            user_email="feedback@example.com",
        )
        UserFeedbackModels.objects.create(
            star_feedback="Helpful recommendations.",
            star_rating=5,
            user_details=user,
            sentiment="very positive",
        )
        session = self.client.session
        session["admin_authenticated"] = True
        session.save()

    def test_admin_navigation_pages_all_open(self):
        route_names = (
            "admin_dashboard",
            "all_users",
            "Randomalgo",
            "admin_graph",
            "user_feedbacks",
            "user_sentiment",
            "user_graph",
        )

        for route_name in route_names:
            with self.subTest(route_name=route_name):
                response = self.client.get(reverse(route_name))
                self.assertEqual(response.status_code, 200)

    def test_all_users_page_displays_email(self):
        response = self.client.get(reverse("all_users"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "feedback@example.com")

    def test_dashboard_no_longer_shows_pending_approval(self):
        UserDetails.objects.create(
            user_username="Rejected User",
            user_email="rejected@example.com",
            user_status="Rejected",
        )
        response = self.client.get(reverse("admin_dashboard"))

        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, "Pending Approval")
        self.assertNotContains(response, "Review Pending")
        self.assertNotContains(response, "widthratio")
        self.assertContains(response, 'aria-valuenow="50"')
        self.assertContains(response, 'style="width: 50%;"')

    def test_sentiment_page_renders_feedback(self):
        response = self.client.get(reverse("user_sentiment"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Very Positive")
        self.assertContains(response, "Helpful recommendations.")

    def test_feedback_pages_and_graph_open_using_current_model_fields(self):
        feedback_response = self.client.get(reverse("user_feedbacks"))
        sentiment_response = self.client.get(reverse("user_sentiment"))
        graph_response = self.client.get(reverse("user_graph"))

        self.assertEqual(feedback_response.status_code, 200)
        self.assertContains(feedback_response, "Feedback User")
        self.assertEqual(sentiment_response.status_code, 200)
        self.assertContains(sentiment_response, "Very Positive")
        self.assertEqual(graph_response.status_code, 200)
        self.assertEqual(
            [
                graph_response.context[key]
                for key in ("vp", "p", "ne", "n", "vn")
            ],
            [1, 0, 0, 0, 0],
        )
        self.assertContains(graph_response, "data: counts,")
