from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .forms import CustomUserCreationForm, CustomUserChangeForm
from .models import CustomUser, HL7Message, TraumaSuite

class CustomUserAdmin(UserAdmin):
    add_form = CustomUserCreationForm
    form = CustomUserChangeForm
    model = CustomUser
    list_display = ('email', 'is_staff', 'is_active',)
    list_filter = ('email', 'is_staff', 'is_active',)
    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Permissions', {'fields': ('is_staff', 'is_active')}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'name', 'password1', 'password2', 'is_staff', 'is_active')}
        ),
    )
    search_fields = ('email',)
    ordering = ('email',)

class HL7MessageAdmin(admin.ModelAdmin):
    list_display = ('id', "raw_message","message_type","sending_application","sending_facility","message_control_id","processed","error_message","received_at")
    list_filter = ('id', "raw_message","message_type","sending_application","sending_facility","message_control_id","processed","error_message","received_at")
    search_fields = ['id', "raw_message","message_type","sending_application","sending_facility","message_control_id","processed","error_message","received_at"]
    list_per_page = 20

    ordering = ('-received_at',)

@admin.register(TraumaSuite)
class TraumaSuiteAdmin(admin.ModelAdmin):
    # =========================
    # LIST PAGE
    # =========================
    list_display = (
        "id",
        "patient_full_name",
        "patient_id",
        "visit_id",
        "system_mrn_no",
        "sex",
        "age",
        "injury_incident_date",
        "hospital_arrival_date",
        "hospital_discharge_date",
        "missing_mandatory_field",
        "error_found",
        "mapping_error_found",
        "time_stamp",
    )

    list_filter = (
        "sex",
        "race",
        "gender",
        "work_related_injury",
        "arrive_by_ems",
        "missing_mandatory_field",
        "error_found",
        "mapping_error_found",
        "injury_incident_date",
        "hospital_arrival_date",
        "hospital_discharge_date",
        "time_stamp",
    )

    search_fields = (
        "patient_id",
        "patient_no",
        "system_mrn_no",
        "visit_id",
        "first_name",
        "last_name",
        "middle_name",
        "ssn",
        "HospitalAccountRecord",
        "StateTraumaNumber",
        "RegionalTraumaNumber",
        "HospitalSystemTraumaNumber",
    )

    ordering = ("-time_stamp",)

    readonly_fields = (
        "ehr_name",
        "time_stamp",
        "missing_mandatory_field",
        "missing_mandatory_field_message",
        "error_found",
        "error_message",
        "mapping_error_found",
        "mapping_error_message",
    )

    list_per_page = 25

    date_hierarchy = "hospital_arrival_date"

    # =========================
    # FIELDSETS
    # =========================
    fieldsets = (
        (
            "EHR Information",
            {
                "fields": (
                    ("ehr_system", "ehr_name"),
                    ("patient_id", "patient_no"),
                    ("system_mrn_no", "visit_id"),
                )
            },
        ),

        (
            "Patient Information",
            {
                "fields": (
                    ("first_name", "middle_name", "last_name"),
                    ("date_of_birth", "age", "age_unit"),
                    ("sex", "gender"),
                    ("sex_assigned_at_birth",),
                    ("ethnicity", "race"),
                    ("ssn",),
                )
            },
        ),

        (
            "Home Address",
            {
                "classes": ("collapse",),
                "fields": (
                    ("alternative_home_residence",),
                    ("home_address1", "home_address2"),
                    ("home_address3",),
                    ("home_city", "home_state"),
                    ("home_county", "home_postal_code"),
                    ("home_country",),
                ),
            },
        ),

        (
            "Secondary Address",
            {
                "classes": ("collapse",),
                "fields": (
                    ("secondary_address1", "secondary_address2"),
                    ("secondary_address3",),
                    ("secondary_city", "secondary_state"),
                    ("secondary_county", "secondary_zip_code"),
                    ("secondary_country",),
                ),
            },
        ),

        (
            "Facility",
            {
                "fields":(
                    ("ems_RF_facility_id"),
                    ( 
                        "transferring_facility_arrival_date",
                        "transferring_facility_arrival_time",
                    ),
                    (
                        "transferring_facility_departure_date",
                        "transferring_facility_departure_time",
                    ),
                )
            }
            
        ),

        (
            "Injury Information",
            {
                "fields": (
                    ("injury_incident_date", "injury_incident_time"),
                    (
                        "injury_incident_city",
                        "injury_incident_state",
                        "injury_incident_zip",
                    ),
                    (
                        "injury_incident_county",
                        "injury_incident_country",
                    ),
                    ("mechanism_of_injury",),
                    ("protective_device", "airbag_deployment"),
                    ("child_specific_restraint",),
                    ("work_related_injury",),
                )
            },
        ),

        (
            "EMS / Transport",
            {
                "classes": ("collapse",),
                "fields": (
                    ("transferring", "arrive_by_ems"),
                    ("transport_to_hospital", "other_transport"),
                    ("EMSIncidentNumber", "EMSNPInumber"),
                    ("ems_dispatch_date", "ems_dispatch_time"),
                    ("scene_arrival_date", "scene_arrival_time"),
                    ("scene_departure_date", "scene_departure_time"),
                    ("scene_duration",),
                ),
            },
        ),

        (
            "Initial Field Vitals",
            {
                "classes": ("collapse",),
                "fields": (
                    (
                        "initial_field_systolic_blood_pressure",
                        "initial_field_diastolic_blood_pressure",
                    ),
                    (
                        "initial_field_pulse_rate",
                        "initial_field_respiratory_rate",
                    ),
                    ("initial_field_oxygen_saturation",),
                    (
                        "initial_field_gcs_eye",
                        "initial_field_gcs_verbal",
                        "initial_field_gcs_motor",
                        "initial_field_gcs_total",
                    ),
                ),
            },
        ),

        (
            "Hospital Arrival",
            {
                "fields": (
                    ("hospital_arrival_date", "hospital_arrival_time"),
                    (
                        "hospital_systolic_blood_pressure",
                        "hospital_diastolic_blood_pressure",
                    ),
                    (
                        "hospital_pulse_rate",
                        "hospital_respiratory_rate",
                    ),
                    ("hospital_temperature",),
                    (
                        "hospital_oxygen_saturation",
                        "hospital_supplemental_oxygen",
                    ),
                )
            },
        ),

        (
            "Hospital GCS",
            {
                "classes": ("collapse",),
                "fields": (
                    (
                        "hospital_gcs_eye",
                        "hospital_gcs_verbal",
                        "hospital_gcs_motor",
                        "hospital_gcs_total",
                    ),
                    (
                        "hospital_gcs_40_eye",
                        "hospital_gcs_40_verbal",
                        "hospital_gcs_40_motor",
                        "hospital_gcs_40_total",
                    ),
                    ("hospital_gcs_40_pupillary_reactivity",),
                ),
            },
        ),

        (
            "Admission / Discharge",
            {
                "fields": (
                    ("hospital_admission_date", "hospital_admission_time"),
                    ("hospital_admission_type",),
                    (
                        "hospital_discharge_date",
                        "hospital_discharge_time",
                    ),
                    (
                        "hospital_physical_discharge_date",
                        "hospital_physical_discharge_time",
                    ),
                    ("hospital_discharge_disposition",),
                )
            },
        ),

        (
            "Procedures & Treatment",
            {
                "classes": ("collapse",),
                "fields": (
                    ("HospitalProcedureIcd10",),
                    (
                        "HospitalProcedureStartDate",
                        "HospitalProcedureStartTime",
                    ),
                    ("Angiography",),
                    ("AngiographyDate", "AngiographyTime"),
                    ("AntiBioticTherapy",),
                    (
                        "AntiBioticTherapyDate",
                        "AntiBioticTherapyTime",
                    ),
                    ("VteProphylaxisType",),
                    (
                        "VteProphylaxisDate",
                        "VteProphylaxisTime",
                    ),
                ),
            },
        ),

        (
            "TBI Information",
            {
                "classes": ("collapse",),
                "fields": (
                    ("TbiHighestTotalGcs", "TbiGcsMotor"),
                    ("TbiGcsQualifier", "TbiGcs40Motor"),
                    ("TbiCerebralMonitor",),
                    (
                        "TbiCerebralMonitorDate",
                        "TbiCerebralMonitorTime",
                    ),
                ),
            },
        ),

        (
            "Billing & Outcome",
            {
                "classes": ("collapse",),
                "fields": (
                    ("PrimaryMethodPayment",),
                    ("total_icu_los", "total_ventilator_days"),
                    ("HospitalAccountRecord",),
                ),
            },
        ),

        (
            "Validation / Errors",
            {
                "classes": ("collapse",),
                "fields": (
                    ("missing_mandatory_field",),
                    ("missing_mandatory_field_message",),
                    ("error_found",),
                    ("error_message",),
                    ("mapping_error_found",),
                    ("mapping_error_message",),
                ),
            },
        ),
    )

    # =========================
    # CUSTOM DISPLAY METHODS
    # =========================
    @admin.display(description="Patient Name")
    def patient_full_name(self, obj):
        return f"{obj.first_name} {obj.last_name}"

    # =========================
    # PERFORMANCE
    # =========================
    show_full_result_count = False

admin.site.register(CustomUser, CustomUserAdmin)
admin.site.register(HL7Message, HL7MessageAdmin)
admin.site.site_header = 'Hl7server'
admin.site.site_title = 'Hl7server'
admin.site.index_title = 'Feature Areas'
