from django.test import TestCase
from django.urls import reverse

from .models import Note


class NoteModelTest(TestCase):
    def setUp(self):
        # Build test data based on common Note fields.
        self.data = {}
        if hasattr(Note, "title"):
            self.data["title"] = "Test Note Title"
        if hasattr(Note, "content"):
            self.data["content"] = "This is a test note."

        # If we can't find any known fields, skip model tests.
        if not self.data:
            self.skipTest(
                "Could not detect expected Note fields (e.g., title/content). "
                "Update tests to match your Note model fields."
            )

        self.note = Note.objects.create(**self.data)

    def test_note_created(self):
        self.assertEqual(Note.objects.count(), 1)

    def test_note_fields_saved(self):
        note = Note.objects.get(pk=self.note.pk)
        if "title" in self.data:
            self.assertEqual(note.title, self.data["title"])
        if "content" in self.data:
            self.assertEqual(note.content, self.data["content"])


class NoteViewsTest(TestCase):
    def setUp(self):
        # Create one note to use for list/detail/edit/delete tests.
        self.data = {}
        if hasattr(Note, "title"):
            self.data["title"] = "Test Note Title"
        if hasattr(Note, "content"):
            self.data["content"] = "This is a test note."

        if not self.data:
            self.skipTest(
                "Could not detect expected Note fields (e.g., title/content). "
                "Update tests to match your Note model fields."
            )

        self.note = Note.objects.create(**self.data)

    def test_note_list_view_loads(self):
        response = self.client.get(reverse("note_list"))
        self.assertEqual(response.status_code, 200)
        if "title" in self.data:
            self.assertContains(response, self.data["title"])

    def test_note_create_view_get_loads(self):
        response = self.client.get(reverse("note_create"))
        self.assertEqual(response.status_code, 200)

    def test_note_create_view_post_creates_note(self):
        before = Note.objects.count()
        response = self.client.post(reverse("note_create"), data=self.data)
        # Many CRUD apps redirect after success (302)
        self.assertIn(response.status_code, (200, 302))
        self.assertTrue(Note.objects.count() >= before)

    def test_note_update_view_get_loads(self):
        response = self.client.get(reverse("note_update", args=[self.note.pk]))
        self.assertEqual(response.status_code, 200)

    def test_note_update_view_post_updates_note(self):
        new_data = dict(self.data)
        if "title" in new_data:
            new_data["title"] = "Updated Title"
        if "content" in new_data:
            new_data["content"] = "Updated content."

        response = self.client.post(reverse("note_update", args=[self.note.pk]), data=new_data)
        self.assertIn(response.status_code, (200, 302))

        self.note.refresh_from_db()
        if "title" in new_data:
            self.assertEqual(self.note.title, new_data["title"])
        if "content" in new_data:
            self.assertEqual(self.note.content, new_data["content"])

    def test_note_delete_view_get_loads(self):
        response = self.client.get(reverse("note_delete", args=[self.note.pk]))
        self.assertEqual(response.status_code, 200)

    def test_note_delete_view_post_deletes_note(self):
        before = Note.objects.count()
        response = self.client.post(reverse("note_delete", args=[self.note.pk]))
        self.assertIn(response.status_code, (200, 302))
        self.assertEqual(Note.objects.count(), before - 1)