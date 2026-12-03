"""Authentication, registration, and staff account-blocking tests."""

from io import StringIO

from django.contrib.auth import get_user_model
from django.core.management import CommandError, call_command
from django.test import TestCase, override_settings
from django.urls import reverse

User = get_user_model()
PASSWORD = "Str0ng-Tutorial-Pass-9842"
FAST_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]


@override_settings(PASSWORD_HASHERS=FAST_HASHERS)
class LoginRequiredTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="reader", password=PASSWORD)

    def test_anonymous_users_are_redirected_to_login(self):
        for url in (reverse("stocks:home"), reverse("stocks:detail", args=["AAPL"])):
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertEqual(response.status_code, 302)
                self.assertTrue(response.url.startswith(f"{reverse('login')}?next="))

    def test_login_grants_access(self):
        response = self.client.post(
            reverse("login"),
            {"username": "reader", "password": PASSWORD},
            follow=True,
        )
        self.assertRedirects(response, reverse("stocks:home"))
        self.assertContains(response, "MarketBoard")
        self.assertIn("_auth_user_id", self.client.session)

    def test_bad_password_does_not_log_in(self):
        response = self.client.post(
            reverse("login"), {"username": "reader", "password": "wrong-password"}
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.context["user"].is_authenticated)
        self.assertContains(response, "Please enter a correct username and password")

    def test_logout_clears_session_and_shows_logged_out_page(self):
        self.client.force_login(self.user)
        response = self.client.post(reverse("logout"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "You are logged out")
        self.assertNotIn("_auth_user_id", self.client.session)


@override_settings(PASSWORD_HASHERS=FAST_HASHERS)
class RegistrationTests(TestCase):
    def registration_data(self, **overrides):
        data = {
            "username": "new_user",
            "email": "new@example.com",
            "password1": PASSWORD,
            "password2": PASSWORD,
        }
        data.update(overrides)
        return data

    def test_registration_page_is_public(self):
        response = self.client.get(reverse("register"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Create an account")

    def test_valid_registration_creates_user_and_logs_in(self):
        response = self.client.post(
            reverse("register"), self.registration_data(), follow=True
        )
        self.assertRedirects(response, reverse("stocks:home"))
        user = User.objects.get(username="new_user")
        self.assertTrue(user.is_active)
        self.assertTrue(user.check_password(PASSWORD))
        self.assertEqual(user.email, "new@example.com")
        self.assertIn("_auth_user_id", self.client.session)
        self.assertContains(response, "Your account was created")

    def test_weak_password_is_rejected(self):
        response = self.client.post(
            reverse("register"),
            self.registration_data(password1="password", password2="password"),
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username="new_user").exists())
        self.assertTrue(response.context["form"].errors)
        self.assertContains(response, "too common")

    def test_mismatched_passwords_are_rejected(self):
        response = self.client.post(
            reverse("register"),
            self.registration_data(password2="Different-Pass-4451"),
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username="new_user").exists())

    def test_authenticated_user_is_redirected_away(self):
        self.client.force_login(User.objects.create_user(username="existing", password=PASSWORD))
        response = self.client.get(reverse("register"))
        self.assertRedirects(response, reverse("stocks:home"))


@override_settings(PASSWORD_HASHERS=FAST_HASHERS)
class BlockingTests(TestCase):
    def setUp(self):
        self.staff = User.objects.create_user(
            username="staffer", password=PASSWORD, is_staff=True
        )
        self.member = User.objects.create_user(username="member", password=PASSWORD)
        self.target = User.objects.create_user(username="target", password=PASSWORD)

    def block(self, username="target", action="block"):
        return self.client.post(
            reverse("block-user"), {"username": username, "action": action}
        )

    def test_anonymous_cannot_reach_or_use_blocking(self):
        page = self.client.get(reverse("block-user"))
        self.assertEqual(page.status_code, 302)
        response = self.block()
        self.assertEqual(response.status_code, 302)
        self.target.refresh_from_db()
        self.assertTrue(self.target.is_active)

    def test_non_staff_cannot_block(self):
        self.client.force_login(self.member)
        response = self.block()
        self.assertEqual(response.status_code, 403)
        self.target.refresh_from_db()
        self.assertTrue(self.target.is_active)

    def test_staff_can_block_and_unblock(self):
        self.client.force_login(self.staff)
        page = self.client.get(reverse("block-user"))
        self.assertEqual(page.status_code, 200)
        self.assertContains(page, "target")

        response = self.block(action="block")
        self.assertRedirects(response, reverse("block-user"))
        self.target.refresh_from_db()
        self.assertFalse(self.target.is_active)

        response = self.block(action="unblock")
        self.assertRedirects(response, reverse("block-user"))
        self.target.refresh_from_db()
        self.assertTrue(self.target.is_active)

    def test_staff_cannot_block_themselves(self):
        self.client.force_login(self.staff)
        response = self.block(username="staffer")
        self.assertRedirects(response, reverse("block-user"))
        self.staff.refresh_from_db()
        self.assertTrue(self.staff.is_active)

    def test_blocked_user_cannot_log_in(self):
        self.target.is_active = False
        self.target.save(update_fields=["is_active"])
        response = self.client.post(
            reverse("login"), {"username": "target", "password": PASSWORD}
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.context["user"].is_authenticated)
        self.assertNotIn("_auth_user_id", self.client.session)
        # ModelBackend refuses inactive accounts before AuthenticationForm can
        # give its more specific "inactive" message.
        self.assertContains(response, "Please enter a correct username and password")

    def test_admin_action_blocks_selected_users(self):
        self.staff.is_superuser = True
        self.staff.save(update_fields=["is_superuser"])
        self.client.force_login(self.staff)

        response = self.client.post(
            reverse("admin:auth_user_changelist"),
            {
                "action": "block_selected_users",
                "_selected_action": [self.target.pk],
            },
            follow=True,
        )

        self.assertEqual(response.status_code, 200)
        self.target.refresh_from_db()
        self.assertFalse(self.target.is_active)
        self.assertContains(response, "Blocked 1 user")

    def test_active_session_is_ended_when_account_is_deactivated(self):
        self.client.force_login(self.target)
        response = self.client.get(reverse("stocks:home"))
        self.assertEqual(response.status_code, 200)

        # Simulate an administrator blocking the account while a session exists.
        self.target.is_active = False
        self.target.save(update_fields=["is_active"])

        response = self.client.get(reverse("stocks:home"), follow=True)
        self.assertRedirects(
            response, f"{reverse('login')}?next={reverse('stocks:home')}"
        )
        self.assertNotIn("_auth_user_id", self.client.session)
        self.assertContains(response, "account has been deactivated")


class BlockCommandsTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="commanduser", password=PASSWORD)

    def test_block_and_unblock_commands(self):
        out = StringIO()
        call_command("block_user", "commanduser", stdout=out)
        self.assertIn("Blocked commanduser", out.getvalue())
        self.user.refresh_from_db()
        self.assertFalse(self.user.is_active)

        out = StringIO()
        call_command("unblock_user", "COMMANDUSER", stdout=out)
        self.assertIn("Unblocked commanduser", out.getvalue())
        self.user.refresh_from_db()
        self.assertTrue(self.user.is_active)

    def test_unknown_user_is_an_error(self):
        with self.assertRaises(CommandError):
            call_command("block_user", "does-not-exist", stdout=StringIO())
