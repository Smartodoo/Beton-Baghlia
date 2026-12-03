from odoo import fields, models

# Les champs flotte / chauffeur génériques (ancien matricule, société d'appartenance,
# permis, consommation moyenne, infos véhicule sur les contrats, pièces jointes des
# contrats...) sont définis dans fleet_customisation. Ici : uniquement le spécifique béton.


class FleetVehicle(models.Model):
    _inherit = 'fleet.vehicle'

    capacite_m3 = fields.Float(string="Capacité (m³)")
    cout_km = fields.Float(string="Coût par km")
    etat_camion = fields.Selection([
        ('disponible', 'Disponible'),
        ('en_mission', 'En mission'),
        ('en_panne', 'En panne'),
        ('en_maintenance', 'En maintenance'),
    ], string="État opérationnel", default='disponible', tracking=True)
    document_ids = fields.Many2many(
        'ir.attachment', 'fleet_vehicle_ir_attachment_rel',
        'vehicle_id', 'attachment_id',
        string="Pièces jointes")

    def _get_chauffeur_employee(self):
        """Employé correspondant au conducteur (driver_id) de la fiche véhicule."""
        self.ensure_one()
        employee = self.env['hr.employee']
        if 'driver_employee_id' in self._fields and self.driver_employee_id:
            return self.driver_employee_id
        if not self.driver_id:
            return employee
        employees = employee.search([('work_contact_id', '=', self.driver_id.id)])
        return employees.filtered(lambda e: e.role_employe == 'chauffeur')[:1] or employees[:1]


class FleetVehicleLogContract(models.Model):
    _inherit = 'fleet.vehicle.log.contract'

    # Infos béton du véhicule, affichées sur le contrat
    vehicle_capacite_m3 = fields.Float(
        string="Capacité (m³)",
        related='vehicle_id.capacite_m3', readonly=True, store=False)
    vehicle_consommation_moyenne = fields.Float(
        string="Consommation moyenne (L/100km)",
        related='vehicle_id.consommation_moyenne', readonly=True, store=False)
    vehicle_cout_km = fields.Float(
        string="Coût par km",
        related='vehicle_id.cout_km', readonly=True, store=False)
    vehicle_etat_camion = fields.Selection(
        related='vehicle_id.etat_camion', string="État opérationnel",
        readonly=True, store=False)
