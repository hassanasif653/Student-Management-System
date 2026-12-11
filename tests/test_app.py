import os
import tempfile
import unittest
import app.app as app_module


class StudentManagementTestCase(unittest.TestCase):
    def setUp(self):
        self.db_fd, self.temp_db_path = tempfile.mkstemp()
        app_module.DB_PATH = self.temp_db_path
        app_module.init_db()
        app_module.app.config["TESTING"] = True
        self.client = app_module.app.test_client()

    def tearDown(self):
        os.close(self.db_fd)
        os.remove(self.temp_db_path)

    def test_add_and_view_student(self):
        response = self.client.post(
            "/add",
            data={
                "name": "Hassan Asif",
                "email": "hassan@example.com",
                "course": "DevOps",
            },
            follow_redirects=True,
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Hassan Asif", response.data)

    def test_update_student(self):
        self.client.post(
            "/add",
            data={
                "name": "Ali Raza",
                "email": "ali@example.com",
                "course": "SE",
            },
        )
        response = self.client.post(
            "/update/1",
            data={
                "name": "Ali Raza",
                "email": "ali@example.com",
                "course": "CS",
            },
            follow_redirects=True,
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"CS", response.data)

    def test_delete_student(self):
        self.client.post(
            "/add",
            data={
                "name": "Ayesha Noor",
                "email": "ayesha@example.com",
                "course": "AI",
            },
        )
        response = self.client.post("/delete/1", follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertNotIn(b"Ayesha Noor", response.data)


if __name__ == "__main__":
    unittest.main()