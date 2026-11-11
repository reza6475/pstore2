from django import forms
from jalali_suite.forms import JalaliDateField
from jalali_suite.widgets import AdminJalaliDateWidget

class OrderDateRangeForm(forms.Form):
    start_date = JalaliDateField(
        required=False,
        widget=AdminJalaliDateWidget()
    )
    end_date = JalaliDateField(
        required=False,
        widget=AdminJalaliDateWidget()
    )

    def clean(self):
    # داده های اعتبار سنجی شده فرم را انتخاب می کند
        cleaned_data = super().clean()
# مقدار هر فیلد را بدون ایجاد خطادر صورت خالی بودن می خواند
        start_date = cleaned_data.get("start_date")
        end_date = cleaned_data.get("end_date")
# مقایسه تاریخ ها فقط وقتی انجام می شود که هر دو تاریخ وجود داشته باشد
        if start_date and end_date and start_date > end_date:
            raise forms.ValidationError(
                "تاریخ شروع نمی‌تواند بعد از تاریخ پایان باشد."
            )

        return cleaned_data