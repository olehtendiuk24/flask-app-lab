import unittest
from app import create_app, db
from app.users.models import User


class UserAuthTestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app("testing")
        self.client = self.app.test_client()

        with self.app.app_context():
            db.create_all()

    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.drop_all()

    def test_register_page_loads(self):
        """Перевірка коректного завантаження сторінки реєстрації (GET)"""
        response = self.client.get("/users/register")
        self.assertEqual(response.status_code, 200)
        self.assertIn("Реєстрація".encode("utf-8"), response.data)

    def test_login_page_loads(self):
        """Перевірка коректного завантаження сторінки входу (GET)"""
        response = self.client.get("/users/login")
        self.assertEqual(response.status_code, 200)
        self.assertIn("ВХІД".encode("utf-8"), response.data)

    def test_user_registration_and_password_hashing(self):
        """Тестування реєстрації нового користувача та хешування пароля у БД"""
        response = self.client.post(
            "/users/register",
            data={
                "username": "test_student",
                "email": "student@example.com",
                "password": "securepassword123",
                "confirm_password": "securepassword123",
            },
            follow_redirects=True,
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Account created for test_student!", response.data)

        with self.app.app_context():
            user = db.session.scalar(db.select(User).where(User.email == "student@example.com"))
            self.assertIsNotNone(user)
            self.assertEqual(user.username, "test_student")
            self.assertNotEqual(user.password, "securepassword123")
            self.assertTrue(user.check_password("securepassword123"))
            self.assertFalse(user.check_password("wrongpassword"))

    def test_duplicate_registration_validation(self):
        """Перевірка заборони реєстрації дубліката email або username"""
        with self.app.app_context():
            existing = User(username="existing_user", email="dup@example.com")
            existing.set_password("password123")
            db.session.add(existing)
            db.session.commit()

        response = self.client.post(
            "/users/register",
            data={
                "username": "existing_user",
                "email": "dup@example.com",
                "password": "password123",
                "confirm_password": "password123",
            },
            follow_redirects=True,
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("вже існує".encode("utf-8"), response.data)

    def test_login_and_logout_flow(self):
        """Тестування входу, доступу до захищеного акаунту та виходу"""
        with self.app.app_context():
            user = User(username="oleh_dev", email="oleh@example.com")
            user.set_password("mypassword123")
            db.session.add(user)
            db.session.commit()

        # Спроба зайти на захищену сторінку без входу -> редірект на login
        unauth_resp = self.client.get("/users/account", follow_redirects=True)
        self.assertIn(b"Please log in to access this page.", unauth_resp.data)

        # Успішний вхід
        login_resp = self.client.post(
            "/users/login",
            data={
                "email": "oleh@example.com",
                "password": "mypassword123",
                "remember": False,
            },
            follow_redirects=True,
        )
        self.assertEqual(login_resp.status_code, 200)
        self.assertIn(b"You logged in successfully!", login_resp.data)
        self.assertIn(b"Welcome, oleh_dev!", login_resp.data)

        # Доступ до списку користувачів після входу
        list_resp = self.client.get("/users/users_list")
        self.assertEqual(list_resp.status_code, 200)
        self.assertIn(b"oleh_dev", list_resp.data)

        # Вихід із системи
        logout_resp = self.client.get("/users/logout", follow_redirects=True)
        self.assertEqual(logout_resp.status_code, 200)
        self.assertIn(b"You have successfully logged out.", logout_resp.data)

        # Перевірка, що після виходу /users/account знову закритий
        after_logout_resp = self.client.get("/users/account", follow_redirects=True)
        self.assertIn(b"Please log in to access this page.", after_logout_resp.data)


if __name__ == "__main__":
    unittest.main()