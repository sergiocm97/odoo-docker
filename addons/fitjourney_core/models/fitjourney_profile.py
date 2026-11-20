from dateutil.relativedelta import relativedelta

from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError


class FitJourneyProfile(models.Model):
    _name = "fitjourney.profile"
    _description = "FitJourney Profile"
    _order = "user_id"

    _latest_metric_field_by_code = {
        "weight": "latest_weight",
        "height": "latest_height",
        "muscle_mass_percentage": "latest_muscle_mass_percentage",
        "body_fat_percentage": "latest_body_fat_percentage",
        "resting_heart_rate": "latest_resting_heart_rate",
        "waist_circumference": "latest_waist_circumference",
    }

    user_id = fields.Many2one(
        "res.users",
        required=True,
        default=lambda self: self.env.user,
        ondelete="cascade",
        readonly=True,
    )
    name = fields.Char(
        related="user_id.name",
        store=True,
        readonly=True,
    )
    lang = fields.Selection(
        related="user_id.lang",
        store=True,
    )
    tz = fields.Selection(
        related="user_id.tz",
        store=True,
    )
    birth_date = fields.Date()
    age = fields.Integer(compute="_compute_age")
    metric_ids = fields.One2many(
        "fitjourney.metric",
        "profile_id",
    )
    latest_weight = fields.Float(compute="_compute_latest_metrics")
    latest_height = fields.Float(compute="_compute_latest_metrics")
    latest_muscle_mass_percentage = fields.Float(
        compute="_compute_latest_metrics"
    )
    latest_body_fat_percentage = fields.Float(compute="_compute_latest_metrics")
    latest_resting_heart_rate = fields.Float(compute="_compute_latest_metrics")
    latest_waist_circumference = fields.Float(compute="_compute_latest_metrics")
    body_mass_index = fields.Float(
        compute="_compute_body_mass_index",
        digits=(16, 2),
        help=(
            "Calculated by dividing the latest weight in kilograms by the "
            "square of the latest height in metres. Adult reference ranges: "
            "below 18.5, underweight; 18.5-24.9, normal weight; 25.0-29.9, "
            "pre-obesity; 30.0-34.9, obesity class I; 35.0-39.9, obesity "
            "class II; 40.0 or above, obesity class III. BMI is a screening "
            "indicator, not a diagnosis, and these adult ranges must not be "
            "applied directly to children or adolescents."
        ),
    )
    waist_to_height_ratio = fields.Float(
        compute="_compute_waist_to_height_ratio",
        digits=(16, 2),
        help=(
            "Calculated by dividing the latest waist circumference by the "
            "latest height, using centimetres for both measurements. NICE "
            "reference ranges: 0.40-0.49, healthy central adiposity; "
            "0.50-0.59, increased central adiposity; 0.60 or above, high "
            "central adiposity. A simple reference is to keep the waist below "
            "half of the height. This is a screening indicator, not a "
            "diagnosis. For adults, these ranges are mainly recommended when "
            "BMI is below 35 kg/m²."
        ),
    )
    active = fields.Boolean(default=True)

    _user_unique = models.Constraint(
        "UNIQUE(user_id)",
        "Each user can only have one FitJourney profile.",
    )

    @api.depends("birth_date")
    @api.depends_context("tz")
    def _compute_age(self):
        today = fields.Date.context_today(self)
        for profile in self:
            profile.age = (
                relativedelta(today, profile.birth_date).years
                if profile.birth_date
                else 0
            )

    @api.depends(
        "metric_ids.measured_at",
        "metric_ids.metric_type_id.code",
        "metric_ids.value",
    )
    def _compute_latest_metrics(self):
        field_names = tuple(self._latest_metric_field_by_code.values())
        for profile in self:
            for field_name in field_names:
                profile[field_name] = False

        profiles_by_id = {profile.id: profile for profile in self if profile.id}
        if not profiles_by_id:
            return

        metrics = self.env["fitjourney.metric"].search(
            [
                ("profile_id", "in", list(profiles_by_id)),
                (
                    "metric_type_id.code",
                    "in",
                    list(self._latest_metric_field_by_code),
                ),
            ],
            order="measured_at desc, id desc",
        )
        assigned_fields = set()
        for metric in metrics:
            field_name = self._latest_metric_field_by_code.get(
                metric.metric_type_id.code
            )
            assignment_key = (metric.profile_id.id, field_name)
            if field_name and assignment_key not in assigned_fields:
                profiles_by_id[metric.profile_id.id][field_name] = metric.value
                assigned_fields.add(assignment_key)

    @api.depends("latest_weight", "latest_height")
    def _compute_body_mass_index(self):
        for profile in self:
            if profile.latest_weight and profile.latest_height:
                height_in_metres = profile.latest_height / 100
                profile.body_mass_index = profile.latest_weight / (
                    height_in_metres**2
                )
            else:
                profile.body_mass_index = False

    @api.depends("latest_waist_circumference", "latest_height")
    def _compute_waist_to_height_ratio(self):
        for profile in self:
            if profile.latest_waist_circumference and profile.latest_height:
                profile.waist_to_height_ratio = (
                    profile.latest_waist_circumference / profile.latest_height
                )
            else:
                profile.waist_to_height_ratio = False

    @api.constrains("birth_date")
    def _check_birth_date(self):
        today = fields.Date.context_today(self)
        for profile in self:
            if profile.birth_date and profile.birth_date > today:
                raise ValidationError(_("The date of birth cannot be in the future."))

    @api.model
    def action_open_my_profile(self):
        profile = self.with_context(active_test=False).search(
            [("user_id", "=", self.env.user.id)],
            limit=1,
        )
        if not profile:
            profile = self.env.user._create_fitjourney_profiles()

        return {
            "type": "ir.actions.act_window",
            "name": _("My Profile"),
            "res_model": self._name,
            "res_id": profile.id,
            "view_mode": "form",
            "views": [
                (
                    self.env.ref(
                        "fitjourney_core.fitjourney_profile_view_form"
                    ).id,
                    "form",
                )
            ],
            "target": "current",
        }

    def action_open_metric_history(self):
        self.ensure_one()
        metric_code = self.env.context.get("fitjourney_metric_code")
        if metric_code not in self._latest_metric_field_by_code:
            raise UserError(_("The requested metric type is not supported."))

        metric_type = self.env["fitjourney.metric.type"].search(
            [("code", "=", metric_code)],
            limit=1,
        )
        if not metric_type:
            raise UserError(
                _("The requested metric type is not configured.")
            )

        action = self.env["ir.actions.actions"]._for_xml_id(
            "fitjourney_core.fitjourney_metric_action"
        )
        action.update(
            {
                "name": metric_type.name,
                "domain": [
                    ("profile_id", "=", self.id),
                    ("metric_type_id", "=", metric_type.id),
                ],
                "context": {
                    "default_profile_id": self.id,
                    "default_metric_type_id": metric_type.id,
                    "default_measured_at": fields.Datetime.now(),
                },
            }
        )
        return action

    def write(self, values):
        if "user_id" in values and any(
            profile.user_id.id != values["user_id"] for profile in self
        ):
            raise ValidationError(_("The profile owner cannot be changed."))
        return super().write(values)

