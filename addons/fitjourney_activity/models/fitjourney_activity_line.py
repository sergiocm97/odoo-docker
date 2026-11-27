from odoo import api, fields, models


class FitJourneyActivityLine(models.Model):
    _name = "fitjourney.activity.line"
    _description = "FitJourney Activity Line"
    _order = "activity_id, sequence, id"

    activity_id = fields.Many2one(
        "fitjourney.activity",
        required=True,
        ondelete="cascade",
    )
    exercise_id = fields.Many2one(
        "fitjourney.exercise",
        ondelete="restrict",
    )
    sequence = fields.Integer(default=10)
    set_count = fields.Integer(default=1)
    repetitions = fields.Integer()
    weight_kg = fields.Float(digits=(16, 2))
    duration_seconds = fields.Integer()
    distance_km = fields.Float(digits=(16, 3))
    elevation_gain_m = fields.Float(digits=(16, 2))
    average_heart_rate_bpm = fields.Integer()
    total_volume_kg = fields.Float(
        compute="_compute_total_volume_kg",
        store=True,
        digits=(16, 2),
    )
    pace_minutes_per_km = fields.Float(
        compute="_compute_endurance_values",
        store=True,
        digits=(16, 2),
    )
    average_speed_kmh = fields.Float(
        compute="_compute_endurance_values",
        store=True,
        digits=(16, 2),
    )
    note = fields.Text()

    @api.depends("set_count", "repetitions", "weight_kg")
    def _compute_total_volume_kg(self):
        for line in self:
            line.total_volume_kg = (
                line.set_count * line.repetitions * line.weight_kg
            )

    @api.depends("duration_seconds", "distance_km")
    def _compute_endurance_values(self):
        for line in self:
            if line.duration_seconds > 0 and line.distance_km > 0:
                line.pace_minutes_per_km = (
                    line.duration_seconds / 60 / line.distance_km
                )
                line.average_speed_kmh = (
                    line.distance_km * 3600 / line.duration_seconds
                )
            else:
                line.pace_minutes_per_km = False
                line.average_speed_kmh = False
