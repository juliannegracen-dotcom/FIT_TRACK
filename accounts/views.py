
from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.views import LoginView
from django.views.decorators.http import require_POST

from .forms import RegisterForm



def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = RegisterForm(request.POST)

        if form.is_valid():
            user = form.save()

            messages.success(
                request,
                'Registration successful! You can now log in to your account.'
            )

            return redirect('login')

        else:
            messages.error(
                request,
                'Please check the information you entered.'
            )
    else:
        form = RegisterForm()

    return render(request, 'accounts/register.html', {
        'form': form
    })


class CustomLoginView(LoginView):
    template_name = 'accounts/login.html'
    redirect_authenticated_user = True

    def form_valid(self, form):
        messages.success(
            self.request,
            'Welcome back! Ready for your next workout?'
        )
        return super().form_valid(form)


@require_POST
def logout_view(request):
    from django.contrib.auth import logout

    logout(request)

    messages.success(
        request,
        'You have successfully logged out. See you next time!'
    )

    return redirect('login')
