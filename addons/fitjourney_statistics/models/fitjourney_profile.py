from datetime import timezone

from dateutil.relativedelta import relativedelta

from odoo import _, api, fields, models
from odoo.exceptions import AccessError, ValidationError


_PERIODS = {
    "30_days": relativedelta(days=30),
    "90_days": relativedelta(days=90),
    "12_months": relativedelta(months=12),
}

_BODY_SERIES = {
    "weight": "body_weight",
    "body_fat_percentage": "body_fat",
    "resting_heart_rate": "resting_heart_rate",
}


class FitJourneyProfile(models.Model):
    _inherit = "fitjourney.profile"

    @api.model
    def get_progress_data(self, period="30_days", exercise_id=None):
        if not self.env.user.has_group("fitjourney_core.group_fitjourney_user"):
            raise AccessError(_("You do not have access to FitJourney progress."))
        if not isinstance(period, str) or period not in _PERIODS:
            raise ValidationError(_("Select a valid progress period."))
        if exercise_id is not None and (
            type(exercise_id) is not int or exercise_id <= 0
        ):
            raise ValidationError(_("Select a valid exercise."))

        profile = self.with_context(active_test=False).search(
            [("user_id", "=", self.env.uid)],
            limit=1,
        )
        series = {key: [] for key in (*_BODY_SERIES.values(), "bmi", "exercise_weight")}
        result = {"series": series, "exercises": [], "selected_exercise_id": None}
        if not profile:
            return result

        end = fields.Datetime.now()
        start = end - _PERIODS[period]
        profile._populate_body_progress(series, start, end)

        exercises = profile._get_progress_exercises()
        result["exercises"] = [
            {"id": exercise.id, "name": exercise.name} for exercise in exercises
        ]
        if exercise_id is None:
            selected = exercises[:1]
        else:
            selected = exercises.filtered(lambda exercise: exercise.id == exercise_id)
        if selected:
            result["selected_exercise_id"] = selected.id
            series["exercise_weight"] = profile._get_weight_progress(
                selected.id, start, end
            )
        return result

    def _populate_body_progress(self, series, start, end):
        metrics = self.env["fitjourney.metric"]
        profile_domain = [("profile_id", "=", self.id)]
        measurements = metrics.search_fetch(
            profile_domain + [
                ("metric_type_id.code", "in", [*_BODY_SERIES, "height"]),
                ("measured_at", ">=", start),
                ("measured_at", "<=", end),
            ],
            ["metric_type_id", "measured_at", "value"],
            order="measured_at, id",
        )
        baseline_height = metrics.search(
            profile_domain + [
                ("metric_type_id.code", "=", "height"),
                ("measured_at", "<", start),
                ("value", ">", 0),
            ],
            order="measured_at desc, id desc",
            limit=1,
        )
        height_cm = baseline_height.value if baseline_height else None
        heights = (
            measurement
            for measurement in measurements
            if measurement.metric_type_id.code == "height" and measurement.value > 0
        )
        next_height = next(heights, None)

        for measurement in measurements:
            code = measurement.metric_type_id.code
            if code not in _BODY_SERIES:
                continue
            point = self._progress_point(measurement.measured_at, measurement.value)
            series[_BODY_SERIES[code]].append(point)
            if code == "weight":
                while next_height and next_height.measured_at <= measurement.measured_at:
                    height_cm = next_height.value
                    next_height = next(heights, None)
                if height_cm is not None:
                    bmi = measurement.value / (height_cm / 100) ** 2
                    series["bmi"].append({
                        "timestamp": point["timestamp"],
                        "value": round(bmi, 2),
                    })

    def _get_progress_exercises(self):
        grouped = self.env["fitjourney.activity.line"]._read_group(
            [("activity_id.profile_id", "=", self.id), ("exercise_id", "!=", False)],
            groupby=["exercise_id"],
        )
        exercise_ids = [exercise.id for (exercise,) in grouped]
        exercises = self.env["fitjourney.exercise"].with_context(active_test=False)
        return exercises.search_fetch(
            [("id", "in", exercise_ids)], ["name"], order="name, id"
        )

    def _get_weight_progress(self, exercise_id, start, end):
        grouped = self.env["fitjourney.activity.line"]._read_group(
            [
                ("activity_id.profile_id", "=", self.id),
                ("exercise_id", "=", exercise_id),
                ("activity_id.started_at", ">=", start),
                ("activity_id.started_at", "<=", end),
                ("weight_kg", ">", 0),
            ],
            groupby=["activity_id"],
            aggregates=["weight_kg:max"],
        )
        return [
            self._progress_point(activity.started_at, max_weight)
            for activity, max_weight in sorted(
                grouped, key=lambda row: (row[0].started_at, row[0].id)
            )
        ]

    @staticmethod
    def _progress_point(measured_at, value):
        return {
            "timestamp": int(measured_at.replace(tzinfo=timezone.utc).timestamp() * 1000),
            "value": value,
        }
