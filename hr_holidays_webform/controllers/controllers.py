from odoo import http

from odoo.addons.cms_form.controllers import main as cms_form_main


class CmsFormPublicController(cms_form_main.CMSFormController):
    # Only the create route is public. The edit route of cms_form is not exposed
    # here at all: the route list below replaces the one of the parent class.
    @http.route(
        ["/cms/create/<string:model>"],
        type="http",
        auth="public",
        website=True,
    )
    def cms_form(self, model, model_id=None, **kw):
        # Never hand request parameters to the form: cms_form would use model_id
        # to edit an existing record and the others to override form attributes
        # (form_data, form_model_fields, ...). Submitted values are read from
        # the request by the form itself.
        return super().cms_form(model, None)

    @http.route(
        "/my/form/submit",
        type="http",
        auth="public",
        methods=["POST"],
        website=True,
        csrf=True,
    )
    def submit_form(self, **kwargs):
        return super().submit_form(**kwargs)


class LeaveRequestSuccessPage(http.Controller):
    @http.route("/leave-request-success", type="http", auth="public", website=True)
    def thank_you(self, **kwargs):
        return http.request.render("hr_holidays_webform.page_leave_request_thankyou")
