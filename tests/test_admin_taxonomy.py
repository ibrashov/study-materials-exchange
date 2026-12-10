"""Admin edits and deletes categories and courses (Update and Delete of taxonomy CRUD), against real PostgreSQL."""
from pg_base import PostgresCase


class CategoryEditDelete(PostgresCase):
    def test_admin_renames_category_and_catalogue_shows_new_name(self):
        response = self.client.patch('/api/admin/categories/1', headers=self.admin,
                                     json={'category_name': '  Lecture Slides ', 'description': 'Weekly slides'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual((response.json()['category_name'], response.json()['description']), ('Lecture Slides', 'Weekly slides'))
        self.assertEqual([c['category_name'] for c in self.client.get('/api/categories').json()['items']], ['Lecture Slides'])

    def test_rename_to_existing_category_is_409(self):
        self.client.post('/api/admin/categories', headers=self.admin, json={'category_name': 'Exam Prep'})
        response = self.client.patch('/api/admin/categories/2', headers=self.admin, json={'category_name': 'Lecture Notes'})
        self.assertEqual(response.status_code, 409)

    def test_admin_deletes_unused_category(self):
        created = self.client.post('/api/admin/categories', headers=self.admin, json={'category_name': 'Exam Prep'}).json()
        self.assertEqual(self.client.delete(f"/api/admin/categories/{created['category_id']}", headers=self.admin).status_code, 204)
        self.assertEqual([c['category_name'] for c in self.client.get('/api/categories').json()['items']], ['Lecture Notes'])

    def test_category_used_by_material_cannot_be_deleted_even_from_trash(self):
        material = self.upload().json()
        self.assertEqual(self.client.delete('/api/admin/categories/1', headers=self.admin).status_code, 409)
        self.client.post(f"/api/materials/{material['material_id']}/trash", headers=self.one)
        self.assertEqual(self.client.delete('/api/admin/categories/1', headers=self.admin).status_code, 409)
        self.assertEqual(len(self.client.get('/api/categories').json()['items']), 1)

    def test_unknown_category_is_404_and_empty_change_is_422(self):
        self.assertEqual(self.client.patch('/api/admin/categories/99', headers=self.admin, json={'category_name': 'X'}).status_code, 404)
        self.assertEqual(self.client.delete('/api/admin/categories/99', headers=self.admin).status_code, 404)
        self.assertEqual(self.client.patch('/api/admin/categories/1', headers=self.admin, json={}).status_code, 422)
        self.assertEqual(self.client.patch('/api/admin/categories/1', headers=self.admin, json={'category_name': '  '}).status_code, 422)


class CourseEditDelete(PostgresCase):
    def test_admin_edits_course_name_and_code(self):
        response = self.client.patch('/api/admin/courses/1', headers=self.admin,
                                     json={'course_name': 'Intro to Programming', 'course_code': 'prog102'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual((response.json()['course_name'], response.json()['course_code']), ('Intro to Programming', 'PROG102'))

    def test_course_code_clash_is_409(self):
        self.assertEqual(self.client.patch('/api/admin/courses/1', headers=self.admin, json={'course_code': 'db101'}).status_code, 409)

    def test_admin_deletes_unused_course_but_not_used_one(self):
        self.upload(course_id=1)
        self.assertEqual(self.client.delete('/api/admin/courses/1', headers=self.admin).status_code, 409)
        self.assertEqual(self.client.delete('/api/admin/courses/2', headers=self.admin).status_code, 204)
        self.assertEqual([c['course_code'] for c in self.client.get('/api/courses').json()['items']], ['PROG101'])


class TaxonomyAccess(PostgresCase):
    def test_students_get_403_and_guests_get_401(self):
        for method, path, body in (('patch', '/api/admin/categories/1', {'category_name': 'X'}), ('delete', '/api/admin/categories/1', None),
                                   ('patch', '/api/admin/courses/1', {'course_name': 'X'}), ('delete', '/api/admin/courses/1', None)):
            kwargs = {'json': body} if body else {}
            self.assertEqual(getattr(self.client, method)(path, **kwargs).status_code, 401, path)
            self.assertEqual(getattr(self.client, method)(path, headers=self.one, **kwargs).status_code, 403, path)
        self.assertEqual(len(self.client.get('/api/categories').json()['items']), 1)
        self.assertEqual(len(self.client.get('/api/courses').json()['items']), 2)
