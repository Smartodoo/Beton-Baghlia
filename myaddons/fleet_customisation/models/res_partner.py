# -*- coding: utf-8 -*-
from odoo import api, fields, models


class ResPartner(models.Model):
    _inherit = 'res.partner'

    is_chauffeur = fields.Boolean(string="Est un chauffeur")

    @api.model_create_multi
    def create(self, vals_list):
        if self.env.context.get('beton_create_chauffeur'):
            for vals in vals_list:
                vals.setdefault('is_chauffeur', True)
        partners = super().create(vals_list)
        if self.env.context.get('beton_create_chauffeur'):
            partners._create_chauffeur_employee()
        return partners

    def _create_chauffeur_employee(self):
        """Conducteur créé depuis la fiche véhicule : crée l'employé lié avec le rôle Chauffeur."""
        ctx = {k: v for k, v in self.env.context.items()
               if not k.startswith('default_') and k != 'beton_create_chauffeur'}
        Employee = self.env['hr.employee'].sudo().with_context(ctx)
        for partner in self.filtered(lambda p: not p.is_company):
            if Employee.search_count([('work_contact_id', '=', partner.id)]):
                continue
            Employee.create({
                'name': partner.name,
                'work_contact_id': partner.id,
                'role_employe': 'chauffeur',
                'company_id': partner.company_id.id or self.env.company.id,
            })
