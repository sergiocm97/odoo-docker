from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class FitJourneyMetric(models.Model):
    _name = "fitjourney.metric"
    _description = "FitJourney Metric"
    _rec_name = "metric_type_id"
    _order = "measured_at desc, id desc"

    profile_id = fields.Many2one(
        "fitjourney.profile",
        required=True,
        default=lambda self: self.env["fitjourney.profile"].search(
            [("user_id", "=", self.env.uid)],
            limit=1,
        ),
        ondelete="cascade",
        readonly=True,
    )
    metric_type_id = fields.Many2one(
        "fitjourney.metric.type",
        required=True,
        ondelete="restrict",
    )
    measured_at = fields.Datetime(
        required=True,
        default=fields.Datetime.now,
    )
    value = fields.Float(required=True)
    unit = fields.Selection(
        related="metric_type_id.unit",
        readonly=True,
    )
    source = fields.Selection(
        selection=[("manual", "Manual")],
        required=True,
        default="manual",
    )
    note = fields.Text()

    @api.constrains("measured_at")
    def _check_measured_at(self):
        now = fields.Datetime.now()
        for metric in self:
            if metric.measured_at and metric.measured_at > now:
                raise ValidationError(
                    _("The measurement date cannot be in the future.")
                )

    @api.constrains("metric_type_id", "value")
    def _check_value(self):
        for metric in self:
            validation_rule = metric.metric_type_id.validation_rule
            if validation_rule == "positive" and metric.value <= 0:
                raise ValidationError(
                    _("The measurement value must be greater than zero.")
                )
            if validation_rule == "percentage" and not 0 <= metric.value <= 100:
                raise ValidationError(
                    _("The percentage value must be between zero and one hundred.")
                )
