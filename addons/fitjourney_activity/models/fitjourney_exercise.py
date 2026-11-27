from odoo import fields, models


class FitJourneyExercise(models.Model):
    _name = "fitjourney.exercise"
    _description = "FitJourney Exercise"
    _order = "name, id"

    name = fields.Char(required=True, translate=True)
    description = fields.Text(translate=True)
    activity_type_ids = fields.Many2many(
        "fitjourney.activity.type",
        "fitjourney_activity_type_exercise_rel",
        "exercise_id",
        "activity_type_id",
    )
    active = fields.Boolean(default=True)
