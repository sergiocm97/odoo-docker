from odoo import api, models


class ResUsers(models.Model):
    _inherit = "res.users"

    @api.model_create_multi
    def create(self, values_list):
        users = super().create(values_list)
        users._create_fitjourney_profiles()
        return users

    def _create_fitjourney_profiles(self):
        Profile = self.env["fitjourney.profile"].sudo()
        existing_user_ids = set(
            Profile.search([("user_id", "in", self.ids)]).mapped("user_id").ids
        )
        values_list = [
            {"user_id": user.id}
            for user in self
            if user.id not in existing_user_ids
        ]
        return Profile.create(values_list) if values_list else Profile
