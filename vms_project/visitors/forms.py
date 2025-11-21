# visitors/forms.py
from django import forms
from .models import VisitRequest
from dashboard.models import Employee, Department

class VisitRequestForm(forms.ModelForm):
    photo = forms.CharField(widget=forms.HiddenInput(), required=False)

    department = forms.ModelChoiceField(
        queryset=Department.objects.all(),
        required=False,
        empty_label="-- Select Department --"
    )

    class Meta:
        model = VisitRequest
        fields = [
            'full_name','email','phone','visit_type',
            'visit_date','visit_time','department',
            'whom_to_meet_employee','purpose','photo'
        ]
        widgets = {
            'visit_date': forms.DateInput(attrs={'type': 'date'}),
            'visit_time': forms.TimeInput(attrs={'type': 'time'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Make all fields required except photo + department
        for fname, field in self.fields.items():
            if fname not in ('photo','department'):
                field.required = True

        # Determine department (if POST-bound)
        dept_id = None
        if self.is_bound:
            dept_val = self.data.get('department')
            if dept_val and dept_val.isdigit():
                dept_id = int(dept_val)

        # ✔ If department selected → filter employees
        if dept_id:
            qs = Employee.objects.filter(department_id=dept_id)
        else:
            # ✔ No department → show all employees (fixes your issue)
            qs = Employee.objects.all()

        # Always show employees normally (never replace with ChoiceField)
        self.fields['whom_to_meet_employee'].queryset = qs

        # Pretty label: “Name (JobRole)”
        def label_from_instance(obj):
            jr = obj.job_role.name if obj.job_role else ""
            return f"{obj.name} ({jr})" if jr else obj.name
        self.fields['whom_to_meet_employee'].label_from_instance = label_from_instance
