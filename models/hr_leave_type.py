from odoo import models, fields


class HrLeaveType(models.Model):
    _inherit = 'hr.leave.type'

    leave_validation_type = fields.Selection(selection_add=[('higher',
                                                             "By Employee's Approver and Time Off Officer"
                                                             " and Higher Person"),
                                                            ('md',
                                                             "By Employee's Approver and Time Off Officer and Higher"
                                                             " Person and Managing Director")])
    higher_authority_id = fields.Many2one('res.users', string='Higher Authority Officer',
                                          help="Choose the Higher Authorities who will be notified to approve"
                                               " allocation or Time Off Request. If empty, nobody will be notified")
    managing_directors_ids = fields.Many2many('res.users', 'director_users', string='Managing Directors',
                                              help="Choose the Managing Directors who will be notified to approve"
                                                   " allocation or Time Off Request. If empty, nobody will be notified")
    maximum_timeoff_day = fields.Integer(string="Maximum Timeoff Day",
                                         help="Maximum timeoff Day taken by this Timeoff Type")

    def unlink(self):
        user = self.env.user
        if user.has_group('custom_timeoff.group_timeoff_md') or user.has_group('hr_holidays.group_hr_holidays_manager'):
            for rec in self:
                # Refuse and delete all related requests and allocations first
                leaves = self.env['hr.leave'].sudo().search([('holiday_status_id', '=', rec.id)])
                for leave in leaves:
                    try:
                        if leave.state in ('validate', 'validate1', 'partial_approved', 'confirm'):
                            leave.sudo().action_refuse()
                    except Exception:
                        pass
                leaves.sudo().unlink()

                allocations = self.env['hr.leave.allocation'].sudo().search([('holiday_status_id', '=', rec.id)])
                for alloc in allocations:
                    try:
                        if getattr(alloc, 'state', False) in ('validate', 'validate1', 'confirm'):
                            alloc.sudo().action_refuse()
                    except Exception:
                        pass
                allocations.sudo().unlink()

            return super(HrLeaveType, self.sudo()).unlink()
        return super().unlink()

