from odoo import Command
from odoo.exceptions import AccessError, ValidationError
from odoo.tests.common import TransactionCase


class TestFitJourneyProfile(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        profile_group = cls.env.ref("fitjourney_core.group_fitjourney_user")
        cls.user_ana = cls.env["res.users"].create(
            {
                "name": "Ana FitJourney",
                "login": "ana.fitjourney",
                "email": "ana@example.test",
                "group_ids": [Command.link(profile_group.id)],
            }
        )
        cls.user_luis = cls.env["res.users"].create(
            {
                "name": "Luis FitJourney",
                "login": "luis.fitjourney",
                "email": "luis@example.test",
                "group_ids": [Command.link(profile_group.id)],
            }
        )
        cls.Profile = cls.env["fitjourney.profile"]
        manager_group = cls.env.ref("fitjourney_core.group_fitjourney_manager")
        cls.user_manager = cls.env["res.users"].create(
            {
                "name": "FitJourney Manager",
                "login": "manager.fitjourney",
                "email": "manager@example.test",
                "group_ids": [Command.link(manager_group.id)],
            }
        )

    def test_one_profile_per_user(self):
        self.Profile.with_user(self.user_ana).create({})

        with self.assertRaises(ValidationError):
            self.Profile.with_user(self.user_ana).create({})

    def test_user_only_sees_own_profile(self):
        ana_profile = self.Profile.with_user(self.user_ana).create({})
        luis_profile = self.Profile.with_user(self.user_luis).create({})

        visible_profiles = self.Profile.with_user(self.user_ana).search([])

        self.assertEqual(visible_profiles, ana_profile)
        with self.assertRaises(AccessError):
            luis_profile.with_user(self.user_ana).write(
                {"birth_date": "2000-01-01"}
            )

    def test_user_cannot_create_another_users_profile(self):
        with self.assertRaises(AccessError):
            self.Profile.with_user(self.user_ana).create(
                {"user_id": self.user_luis.id}
            )

    def test_profile_owner_cannot_be_changed(self):
        profile = self.Profile.with_user(self.user_ana).create({})

        with self.assertRaises(ValidationError):
            profile.with_user(self.user_ana).write({"user_id": self.user_luis.id})

    def test_manager_has_no_implicit_access_to_personal_profiles(self):
        self.Profile.with_user(self.user_ana).create({})
        manager_profile = self.Profile.with_user(self.user_manager).create({})

        visible_profiles = self.Profile.with_user(self.user_manager).search([])

        self.assertEqual(visible_profiles, manager_profile)

    def test_birth_date_cannot_be_in_the_future(self):
        with self.assertRaises(ValidationError):
            self.Profile.with_user(self.user_ana).create(
                {"birth_date": "2999-01-01"}
            )

