from datetime import timedelta

from odoo import Command, fields
from odoo.exceptions import AccessError
from odoo.tests.common import TransactionCase, new_test_user


class TestProgressDashboard(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.user = new_test_user(
            cls.env,
            "fitjourney.statistics.user",
            groups="fitjourney_core.group_fitjourney_user",
        )
        cls.data_admin = new_test_user(
            cls.env,
            "fitjourney.statistics.admin",
            groups="fitjourney_core.group_fitjourney_data_administrator",
        )
        cls.Profile = cls.env["fitjourney.profile"]
        cls.user_profile = cls.Profile.search([("user_id", "=", cls.user.id)])
        cls.admin_profile = cls.Profile.search([("user_id", "=", cls.data_admin.id)])
        cls.now = fields.Datetime.now()
        cls.activity_type = cls.env["fitjourney.activity.type"].create({
            "name": "Statistics Gym",
            "code": "statistics_test_gym",
            "requires_exercise": True,
            "show_weight": True,
        })
        cls.press, cls.squat = cls.env["fitjourney.exercise"].create([
            {
                "name": name,
                "activity_type_ids": [Command.link(cls.activity_type.id)],
            }
            for name in ("Statistics Press", "Statistics Squat")
        ])

    def _add_metric(self, profile, code, value, days_ago):
        return self.env["fitjourney.metric"].create({
            "profile_id": profile.id,
            "metric_type_id": self.env.ref(f"fitjourney_core.metric_type_{code}").id,
            "measured_at": self.now - timedelta(days=days_ago),
            "value": value,
        })

    def _add_activity(self, profile, started_at, exercise, weights):
        return self.env["fitjourney.activity"].create({
            "profile_id": profile.id,
            "activity_type_id": self.activity_type.id,
            "started_at": started_at,
            "line_ids": [
                Command.create({
                    "exercise_id": exercise.id,
                    "repetitions": 5,
                    "weight_kg": weight,
                })
                for weight in weights
            ],
        })

    def test_body_progress_uses_height_at_each_weigh_in(self):
        for code, value, days_ago in (
            ("weight", 78, 45),
            ("height", 180, 40),
            ("weight", 81, 12),
            ("weight", 80, 7),
            ("height", 200, 7),
            ("height", 190, 3),
            ("body_fat_percentage", 18, 4),
            ("resting_heart_rate", 58, 4),
        ):
            self._add_metric(self.user_profile, code, value, days_ago)

        profile = self.Profile.with_user(self.user)
        recent = profile.get_progress_data()["series"]
        self.assertEqual([point["value"] for point in recent["body_weight"]], [81, 80])
        self.assertEqual([point["value"] for point in recent["bmi"]], [25, 20])
        self.assertEqual([point["value"] for point in recent["body_fat"]], [18])
        self.assertEqual([point["value"] for point in recent["resting_heart_rate"]], [58])
        self.assertEqual(
            [point["timestamp"] for point in recent["bmi"]],
            [point["timestamp"] for point in recent["body_weight"]],
        )

        extended = profile.get_progress_data(period="90_days")["series"]
        self.assertEqual(
            [point["value"] for point in extended["body_weight"]], [78, 81, 80]
        )
        self.assertEqual([point["value"] for point in extended["bmi"]], [25, 20])

    def test_weight_progress_keeps_each_session(self):
        first = (self.now - timedelta(days=2)).replace(hour=8)
        second = first + timedelta(hours=3)
        self._add_activity(self.user_profile, first, self.press, [60, 70])
        self._add_activity(self.user_profile, second, self.press, [65])
        self._add_activity(self.user_profile, first, self.squat, [90])
        self.squat.active = False

        profile = self.Profile.with_user(self.user)
        default = profile.get_progress_data()
        self.assertEqual(default["selected_exercise_id"], self.press.id)
        self.assertEqual(
            [item["id"] for item in default["exercises"]], [self.press.id, self.squat.id]
        )
        points = default["series"]["exercise_weight"]
        self.assertEqual([point["value"] for point in points], [70, 65])
        self.assertEqual(points[1]["timestamp"] - points[0]["timestamp"], 3 * 60 * 60 * 1000)

        selected = profile.get_progress_data(exercise_id=self.squat.id)
        self.assertEqual(
            [point["value"] for point in selected["series"]["exercise_weight"]], [90]
        )

    def test_panel_scope_for_user_and_data_administrator(self):
        date = self.now - timedelta(days=1)
        self._add_activity(self.user_profile, date, self.press, [70])
        self._add_activity(self.admin_profile, date, self.squat, [90])
        self._add_metric(self.user_profile, "weight", 80, 1)
        self._add_metric(self.admin_profile, "weight", 95, 1)

        for user, own_exercise, foreign_exercise, own_weight in (
            (self.user, self.press, self.squat, 80),
            (self.data_admin, self.squat, self.press, 95),
        ):
            with self.subTest(user=user.login):
                result = self.Profile.with_user(user).get_progress_data(
                    exercise_id=foreign_exercise.id
                )
                self.assertEqual(
                    [item["id"] for item in result["exercises"]], [own_exercise.id]
                )
                self.assertEqual(
                    [point["value"] for point in result["series"]["body_weight"]],
                    [own_weight],
                )
                self.assertFalse(result["series"]["exercise_weight"])
                self.assertIsNone(result["selected_exercise_id"])

    def test_manager_without_history_sees_an_empty_panel(self):
        manager = new_test_user(
            self.env,
            "fitjourney.statistics.manager",
            groups="fitjourney_core.group_fitjourney_manager",
        )
        self._add_metric(self.user_profile, "weight", 80, 1)
        self._add_activity(self.user_profile, self.now - timedelta(days=1), self.press, [70])

        result = self.Profile.with_user(manager).get_progress_data()
        self.assertFalse(result["exercises"])
        self.assertFalse(any(result["series"].values()))

    def test_panel_rejects_users_outside_fitjourney(self):
        outsider = new_test_user(self.env, "fitjourney.statistics.outsider")
        with self.assertRaises(AccessError):
            self.Profile.with_user(outsider).get_progress_data()

    def test_fitjourney_opens_the_progress_panel(self):
        menus = self.env["ir.ui.menu"].with_user(self.user).load_web_menus(False)
        root = self.env.ref("fitjourney_core.fitjourney_menu_root")
        action = self.env.ref("fitjourney_statistics.fitjourney_statistics_action_progress")
        self.assertEqual(menus[root.id]["actionID"], action.id)
