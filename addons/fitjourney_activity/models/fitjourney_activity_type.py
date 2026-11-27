from odoo import fields, models


class FitJourneyActivityType(models.Model):
    _name = "fitjourney.activity.type"
    _description = "FitJourney Activity Type"
    _order = "sequence, name, id"

    name = fields.Char(required=True, translate=True)
    code = fields.Char(required=True)
    sequence = fields.Integer(default=10)
    requires_exercise = fields.Boolean()
    show_set_count = fields.Boolean()
    show_repetitions = fields.Boolean()
    show_weight = fields.Boolean()
    show_duration = fields.Boolean()
    show_distance = fields.Boolean()
    show_elevation_gain = fields.Boolean()
    show_heart_rate = fields.Boolean()
    show_volume = fields.Boolean()
    show_pace = fields.Boolean()
    show_speed = fields.Boolean()
    exercise_ids = fields.Many2many(
        "fitjourney.exercise",
        "fitjourney_activity_type_exercise_rel",
        "activity_type_id",
        "exercise_id",
    )
    active = fields.Boolean(default=True)

    _code_unique = models.Constraint(
        "UNIQUE(code)",
        "The activity type code must be unique.",
    )
