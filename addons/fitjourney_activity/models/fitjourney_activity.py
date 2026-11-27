from odoo import _, api, fields, models


class FitJourneyActivity(models.Model):
    _name = "fitjourney.activity"
    _description = "FitJourney Activity"
    _order = "started_at desc, id desc"

    name = fields.Char(
        required=True,
        copy=False,
        readonly=True,
        default=lambda self: _("New"),
        index=True,
    )
    profile_id = fields.Many2one(
        "fitjourney.profile",
        required=True,
        default=lambda self: self.env["fitjourney.profile"].search(
            [("user_id", "=", self.env.user.id)],
            limit=1,
        ),
        ondelete="cascade",
    )
    activity_type_id = fields.Many2one(
        "fitjourney.activity.type",
        required=True,
        ondelete="restrict",
    )
    requires_exercise = fields.Boolean(
        related="activity_type_id.requires_exercise",
    )
    show_set_count = fields.Boolean(
        related="activity_type_id.show_set_count",
    )
    show_repetitions = fields.Boolean(
        related="activity_type_id.show_repetitions",
    )
    show_weight = fields.Boolean(
        related="activity_type_id.show_weight",
    )
    show_duration = fields.Boolean(
        related="activity_type_id.show_duration",
    )
    show_distance = fields.Boolean(
        related="activity_type_id.show_distance",
    )
    show_elevation_gain = fields.Boolean(
        related="activity_type_id.show_elevation_gain",
    )
    show_heart_rate = fields.Boolean(
        related="activity_type_id.show_heart_rate",
    )
    show_volume = fields.Boolean(
        related="activity_type_id.show_volume",
    )
    show_pace = fields.Boolean(
        related="activity_type_id.show_pace",
    )
    show_speed = fields.Boolean(
        related="activity_type_id.show_speed",
    )
    started_at = fields.Datetime(
        required=True,
        default=fields.Datetime.now,
    )
    source = fields.Selection(
        selection=[
            ("manual", "Manual"),
            ("imported", "Imported"),
        ],
        required=True,
        default="manual",
    )
    external_reference = fields.Char()
    note = fields.Text()
    line_ids = fields.One2many(
        "fitjourney.activity.line",
        "activity_id",
    )

    _name_unique = models.Constraint(
        "UNIQUE(name)",
        "The activity name must be unique.",
    )

    @api.model_create_multi
    def create(self, values_list):
        for values in values_list:
            if values.get("name", _("New")) == _("New"):
                values["name"] = self.env["ir.sequence"].next_by_code(
                    "fitjourney.activity"
                )
        return super().create(values_list)
