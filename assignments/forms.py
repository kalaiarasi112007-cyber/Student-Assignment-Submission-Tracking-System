
from django import forms
from django.utils import timezone

from .models import Assignment, Submission


class AssignmentForm(forms.ModelForm):

    class Meta:
        model = Assignment
        fields = ['title', 'description', 'deadline']

        widgets = {
            'deadline': forms.DateTimeInput(
                attrs={'type': 'datetime-local'}
            )
        }

    def clean_deadline(self):
        deadline = self.cleaned_data['deadline']

        if deadline <= timezone.now():
            raise forms.ValidationError(
                "Deadline must be in the future."
            )

        return deadline


class SubmissionForm(forms.ModelForm):

    class Meta:
        model = Submission
        fields = ['submitted_file']


class EvaluationForm(forms.ModelForm):

    class Meta:
        model = Submission
        fields = ['marks', 'feedback']

        widgets = {
            'marks': forms.NumberInput(
                attrs={
                    'placeholder': 'Enter marks (0-100)',
                    'min': '0',
                    'max': '100'
                }
            ),
            'feedback': forms.Textarea(
                attrs={
                    'placeholder': 'Enter feedback',
                    'rows': 4
                }
            )
        }

    def clean_marks(self):
        marks = self.cleaned_data.get('marks')

        if marks is not None and not 0 <= marks <= 100:
            raise forms.ValidationError(
                "Marks must be between 0 and 100."
            )

        return marks
