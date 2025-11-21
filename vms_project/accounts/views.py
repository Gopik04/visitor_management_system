from django.shortcuts import render
from django.contrib.auth.views import LoginView
from django.contrib.auth.decorators import login_required
from django.urls import reverse_lazy

class CustomLoginView(LoginView):
    template_name = 'accounts/login.html'

    def get_success_url(self):
        user = self.request.user
        # superuser or 'admin' role -> custom admin dashboard
        if user.is_authenticated and (user.is_superuser or getattr(user, 'role', None) == 'admin'):
            return reverse_lazy('dashboard:admin_dashboard')
        # security/reception -> security dashboard
        if user.is_authenticated and getattr(user, 'role', None) in ('security', 'reception'):
            return reverse_lazy('security:security_dashboard')
        # default -> visitor home
        return reverse_lazy('visitors:home')

@login_required
def profile(request):
    return render(request, 'accounts/profile.html', {'user': request.user})
