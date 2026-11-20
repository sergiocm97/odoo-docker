from odoo import fields, models


class FitJourneyMetricType(models.Model):
    _name = "fitjourney.metric.type"
    _description = "FitJourney Metric Type"
    _order = "sequence, name, id"

    name = fields.Char(required=True, translate=True)
    code = fields.Char(required=True)
    unit = fields.Selection(
        selection=[
            ("kg", "kg"),
            ("cm", "cm"),
            ("percentage", "%"),
            ("bpm", "bpm"),
        ],
        required=True,
    )
    validation_rule = fields.Selection(
        selection=[
            ("positive", "Positive"),
            ("percentage", "Percentage"),
        ],
        required=True,
        default="positive",
    )
    sequence = fields.Integer(default=10)
    active = fields.Boolean(default=True)

    _code_unique = models.Constraint(
        "UNIQUE(code)",
        "The metric type code must be unique.",
    )
