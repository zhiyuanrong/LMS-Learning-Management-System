from django.contrib.auth.forms import UserCreationForm


class SignupForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        fields = ("username", "email")

    def signup_field_errors(self):
        """Translate Django's internal field names into public signup field names."""
        errors = {}
        for field, violations in self.errors.as_data().items():
            for violation in violations:
                if field == "password1":
                    target = "password"
                elif field == "password2":
                    # Django attaches password strength failures to password2.
                    target = "confirm" if violation.code in ("password_mismatch", "required") else "password"
                else:
                    target = field
                errors.setdefault(target, []).extend(str(message) for message in violation.messages)
        return errors
