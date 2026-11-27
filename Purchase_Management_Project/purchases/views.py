from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.db.models import Count, Q, Sum

from purchases.forms import *
from purchases.models import *


def login_view(req):
    form_data = AuthenticationForm(req, data=req.POST or None)
    if req.method == "POST" and form_data.is_valid():
        login(req, form_data.get_user())
        return redirect('dashboard_view')
    context = {
        'form_data': form_data,
        'form_page': 'login',
        'form_title': 'Login Your Account',
        'from_btn': 'Login',
    }
    return render(req, 'master/base-form.html', context)


def register_view(req):
    form_data = RegistrationForm(req.POST or None)
    if req.method == "POST" and form_data.is_valid():
        form_data.save()
        return redirect('login_view')
    context = {
        'form_data': form_data,
        'form_page': 'register',
        'form_title': 'Register Your Information',
        'from_btn': 'Register',
    }
    return render(req, 'master/base-form.html', context)


@login_required
def dashboard_view(req):
    try:
        profile_data = req.user.user_profile
    except UserProfileModel.DoesNotExist:
        messages.warning(req, 'Please Update Your Profile First')
        return redirect('update_profile')
    supplier_wise_summary = SupplierModel.objects.filter(user=req.user).annotate(
        total_purchase_amount=Sum(
            'supplier_purchase__total_amount',
            filter=Q(supplier_purchase__purchased_by=req.user),
            default=0,),
        total_purchase_due=Sum(
            'supplier_purchase__due_amount',
            filter=Q(supplier_purchase__purchased_by=req.user),
            default=0,),
    )
    product_summary = PurchaseModel.objects.filter(
        purchased_by=req.user
    ).values('product_name').annotate(
        total_product_amount=Sum('total_amount', default=0),
    ).order_by('product_name')
    stats_summary = PurchaseModel.objects.filter(purchased_by=req.user).aggregate(
        total_purchases=Count('id'),
        total_purchase_amount=Sum('total_amount', default=0),
        total_purchase_due=Sum('due_amount', default=0),
        total_product_due=Sum('due_amount', default=0),
        total_paid_amount=Sum('paid_amount', default=0),
    )
    context = {
        'supplier_wise_summary': supplier_wise_summary,
        'product_summary': product_summary,
        'stats_summary': stats_summary,
    }
    return render(req, 'dashboard.html', context)

@login_required
def logout_view(req):
    logout(req)
    return redirect('login_view')


@login_required
def profile_page(req):
    try:
        profile_data = req.user.user_profile
    except UserProfileModel.DoesNotExist:
        messages.warning(req, 'Please Update Your Profile First')
        return redirect('update_profile')
    context = {
        'profile_data': profile_data,
    }
    return render(req, 'profile.html', context)


@login_required
def update_profile(req):
    current_user = req.user
    try:
        profile_data = current_user.user_profile
    except:
        profile_data = None
    form_data = UserProfileForm(instance=profile_data)
    if req.method == "POST":
        form_data = UserProfileForm(req.POST,req.FILES,instance=profile_data,)
        if form_data.is_valid():
            profile_data = form_data.save(commit=False)
            profile_data.user = current_user
            profile_data.save()
            return redirect('profile_page')
    context = {
        'form_page': 'Update Profile Page',
        'form_title': 'Update Profile Form',
        'form_data': form_data,
        'from_btn': 'Update',
    }
    return render(req, 'master/base-form.html', context)


@login_required
def supplier_list(req):
    try:
        profile_data = req.user.user_profile
    except UserProfileModel.DoesNotExist:
        messages.warning(req, 'Please Update Your Profile First')
        return redirect('update_profile')
    context = {
        'supplier_data': SupplierModel.objects.filter(user=req.user),
    }
    return render(req, 'supplier_list.html', context)


@login_required
def add_supplier(req):
    try:
        profile_data = req.user.user_profile
    except UserProfileModel.DoesNotExist:
        messages.warning(req, 'Please Update Your Profile First')
        return redirect('update_profile')

    form_data = SupplierForm()
    if req.method == "POST":
        form_data = SupplierForm(req.POST)
        if form_data.is_valid():
            supplier_data = form_data.save(commit=False)
            supplier_data.user = req.user
            supplier_data.save()
            return redirect('supplier_list')

    context = {
        'form_data': form_data,
        'form_page': 'add_supplier',
        'form_title': 'Add Supplier',
        'from_btn': 'Add Supplier',
    }
    return render(req, 'master/base-form.html', context)


@login_required
def supplier_update(req, id):
    supplier_data = get_object_or_404(SupplierModel, id=id, user=req.user)
    form_data = SupplierForm(instance=supplier_data)
    if req.method == "POST":
        form_data = SupplierForm(req.POST, instance=supplier_data)
        if form_data.is_valid():
            supplier_data = form_data.save(commit=False)
            supplier_data.user = req.user
            supplier_data.save()
            return redirect('supplier_list')
    context = {
        'form_data': form_data,
        'form_page': 'update_supplier',
        'form_title': 'Update Supplier',
        'from_btn': 'Update',
    }
    return render(req, 'master/base-form.html', context)


@login_required
def delete_supplier(req, id):
    get_object_or_404(SupplierModel, id=id, user=req.user).delete()
    return redirect('supplier_list')


@login_required
def purchase_list(req):
    try:
        profile_data = req.user.user_profile
    except UserProfileModel.DoesNotExist:
        messages.warning(req, 'Please Update Your Profile First')
        return redirect('update_profile')
    
    purchase_data = PurchaseModel.objects.filter(
        purchased_by=req.user
    ).select_related('user_supplier')
    search = req.GET.get('search')
    if search:
        purchase_data = purchase_data.filter(
            Q(product_name__icontains=search)
            | Q(user_supplier__supplier_name__icontains=search)
        )
    context = {
        'purchase_data': purchase_data,
        'search': search,
    }
    return render(req, 'purchase_list.html', context)


@login_required
def add_purchase(req):
    try:
        profile_data = req.user.user_profile
    except UserProfileModel.DoesNotExist:
        messages.warning(req, 'Please Update Your Profile First')
        return redirect('update_profile')
    form_data = PurchaseForm()
    if req.method == 'POST':
        form_data = PurchaseForm(req.POST)
        if form_data.is_valid():
            purchase_data = form_data.save(commit=False)
            purchase_data.purchased_by = req.user
            purchase_data.subtotal = (
                (purchase_data.quantity or 0) * (purchase_data.unit_price or 0)
            )
            purchase_data.total_amount = purchase_data.subtotal - (
                purchase_data.discount or 0
            )
            purchase_data.due_amount = purchase_data.total_amount - (
                purchase_data.paid_amount or 0
            )
            purchase_data.save()
            return redirect('purchase_list')
    context = {
        'form_data': form_data,
        'form_page': 'add_purchase',
        'form_title': 'Add Purchase',
        'from_btn': 'Add Purchase',
    }
    return render(req, 'master/base-form.html', context)


@login_required
def purchase_update(req, id):
    purchase_data = get_object_or_404(PurchaseModel, id=id, purchased_by=req.user)
    form_data = PurchaseForm(instance=purchase_data)
    if req.method == 'POST':
        form_data = PurchaseForm(req.POST, instance=purchase_data)
        if form_data.is_valid():
            purchase_data = form_data.save(commit=False)
            purchase_data.purchased_by = req.user
            purchase_data.subtotal = (
                (purchase_data.quantity or 0) * (purchase_data.unit_price or 0)
            )
            purchase_data.total_amount = purchase_data.subtotal - (
                purchase_data.discount or 0
            )
            purchase_data.due_amount = purchase_data.total_amount - (
                purchase_data.paid_amount or 0
            )
            purchase_data.save()
            return redirect('purchase_list')
    context = {
        'form_data': form_data,
        'form_page': 'update_purchase',
        'form_title': 'Update Purchase',
        'from_btn': 'Update',
    }
    return render(req, 'master/base-form.html', context)


@login_required
def delete_purchase(req, id):
    get_object_or_404(PurchaseModel, id=id, purchased_by=req.user).delete()
    
    return redirect('purchase_list')
