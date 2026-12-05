from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import ReportForm, SignUpForm
from .models import Report


def home(request):
    reports = Report.objects.filter(is_resolved=False)
    return render(
        request,
        "home.html",
        {
            "lost_reports": reports.filter(kind=Report.Kind.LOST)[:6],
            "found_reports": reports.filter(kind=Report.Kind.FOUND)[:6],
        },
    )


def report_list(request):
    reports = Report.objects.select_related("owner").all()
    query = request.GET.get("q", "").strip()
    kind = request.GET.get("kind", "")
    if query:
        reports = reports.filter(title__icontains=query) | reports.filter(
            location__icontains=query
        )
    if kind in Report.Kind.values:
        reports = reports.filter(kind=kind)
    return render(
        request,
        "report_list.html",
        {"reports": reports.distinct(), "query": query, "selected_kind": kind},
    )


def report_detail(request, pk):
    report = get_object_or_404(Report.objects.select_related("owner"), pk=pk)
    return render(request, "report_detail.html", {"report": report})


@login_required
def report_create(request, kind):
    if kind not in Report.Kind.values:
        raise Http404("Unknown report type.")
    form = ReportForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        report = form.save(commit=False)
        report.owner = request.user
        report.kind = kind
        report.save()
        messages.success(request, "Your item report has been posted.")
        return redirect("report_detail", pk=report.pk)
    return render(
        request,
        "report_form.html",
        {"form": form, "kind": kind, "action": "Post report"},
    )


@login_required
def report_edit(request, pk):
    report = get_object_or_404(Report, pk=pk, owner=request.user)
    form = ReportForm(request.POST or None, request.FILES or None, instance=report)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Your report has been updated.")
        return redirect("report_detail", pk=report.pk)
    return render(
        request,
        "report_form.html",
        {"form": form, "kind": report.kind, "action": "Save changes", "report": report},
    )


@login_required
@require_POST
def report_delete(request, pk):
    report = get_object_or_404(Report, pk=pk, owner=request.user)
    report.delete()
    messages.success(request, "Your report has been deleted.")
    return redirect("report_list")


@login_required
@require_POST
def report_resolve(request, pk):
    report = get_object_or_404(Report, pk=pk, owner=request.user)
    report.is_resolved = True
    report.save(update_fields=["is_resolved"])
    messages.success(request, "Your report has been marked as resolved.")
    return redirect("report_detail", pk=report.pk)


def signup(request):
    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, "Welcome to FindMyItem!")
        return redirect("home")
    return render(request, "registration/signup.html", {"form": form})
