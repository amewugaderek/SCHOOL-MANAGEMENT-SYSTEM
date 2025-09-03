import json

from django.contrib import messages
from django.core.exceptions import ObjectDoesNotExist
from django.db import transaction, IntegrityError
from django.db.models import Q
from django.http import JsonResponse, Http404
from django.shortcuts import get_object_or_404
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.decorators.http import require_POST
from django.views.generic import UpdateView, DetailView
from django_filters.views import FilterView

from authentication.models import User
from config.utils import logger
from school.filters import GradeClassFilter
from school.forms.gradeClass import GradeClassForm
from school.models import Subject
from school.models.GradeClass import GradeClass
from school.models.GradeClassSubject import GradeClassSubject


class GradeClassListView (FilterView):
	model = GradeClass
	template_name = 'system/gradeClass/gradeClass.html'
	context_object_name = 'classes'
	filterset_class = GradeClassFilter
	redirect_url = reverse_lazy ('school:grade-class-list')
	
	def get_context_data (self, **kwargs):
		"""Add custom form and additional context data to the view."""
		context = super ().get_context_data (**kwargs)
		edit_id = self.request.GET.get ('edit')
		if edit_id:
			logger.info (f"User {self.request.user.username} editing class with ID: {edit_id}")
			try:
				instance = get_object_or_404 (GradeClass, id=edit_id)
				context ['form'] = GradeClassForm (instance=instance)
				context ['is_editing'] = True
				context ['edit_class'] = instance
			except Http404:
				logger.warning (f"Invalid class ID {edit_id} provided for editing by user {self.request.user.username}")
				messages.error (self.request, "Invalid class ID provided for editing.")
				context ['form'] = GradeClassForm ()
				context ['is_editing'] = False
		else:
			logger.info (f"User {self.request.user.username} rendering empty form for creating new class")
			context ['form'] = GradeClassForm ()
			context ['is_editing'] = False
		return context
	
	def post (self, request, *args, **kwargs):
		"""Handle form submission for creating, updating, or deleting a class."""
		logger.info (f"Processing POST request for class by user {request.user.username}")
		
		# Handle form submission for creating or updating a class
		edit_id = request.POST.get ('edit_id')
		instance = None
		action = "created"
		if edit_id:
			logger.info (f"Update action triggered for class ID: {edit_id} by user {request.user.username}")
			try:
				instance = get_object_or_404 (GradeClass, id=edit_id)
				action = "updated"
			except Http404:
				logger.warning (f"Invalid class ID {edit_id} provided by user {request.user.username}")
				messages.error (request, "Invalid class ID provided.")
				return redirect (self.redirect_url)
		
		form = GradeClassForm (request.POST, instance=instance)
		if form.is_valid ():
			class_name = form.cleaned_data ['class_name']
			class_teacher = form.cleaned_data ['class_teacher']
			
			# Check if a class with the same name and teacher exists
			if GradeClass.objects.filter (Q (class_name=class_name) & Q (class_teacher=class_teacher)).exists ():
				messages.error (request, f"Class '{class_name}' already exists.", extra_tags="danger")
				return redirect (self.redirect_url)
			
			try:
				
				with transaction.atomic ():
					grade_class = form.save ()
					selected_subjects = form.cleaned_data ['subject']
				
				for subject in selected_subjects:
					GradeClassSubject.objects.create (grade_class_id=grade_class.id, subject_id=subject.id)
				
				logger.info (f"Class '{grade_class.class_name}' {action} successfully by user {request.user.username}")
				messages.success (request, f"Class '{grade_class.class_name}' {action} successfully.",
					extra_tags="success")
				return redirect (self.redirect_url)
			except IntegrityError as e:
				logger.error (f"Database error while {action} class: {str (e)}", exc_info=True)
				messages.error (request, f"A database error occurred while {action} the class.", extra_tags="danger")
				return redirect (self.redirect_url)
			except Exception as e:
				logger.error (f"Unexpected error while {action} class: {str (e)}", exc_info=True)
				messages.error (request, f"An unexpected error occurred while {action} the class.", extra_tags="danger")
				return redirect (self.redirect_url)
		else:
			logger.warning (
				f"Form validation failed while trying to {action} a class by user {request.user.username}. Errors: {form.errors.as_text ()}")
			messages.error (request, f"Error {action} class. Please correct the errors below.", extra_tags="danger")
			self.object_list = self.get_queryset ()
			context = self.get_context_data (form=form)
			if edit_id and instance:
				context ['is_editing'] = True
				context ['edit_class'] = instance
			return self.render_to_response (context)
	
	def get (self, request, *args, **kwargs):
		"""Override GET to log access and handle errors."""
		logger.info (f"User {request.user.username} accessed GradeClassListView")
		try:
			return super ().get (request, *args, **kwargs)
		except Exception as e:
			logger.error (f"Error rendering class list for user {request.user.username}: {str (e)}", exc_info=True)
			messages.error (request, "An error occurred while loading the class list.", extra_tags="danger")
			return redirect (self.redirect_url)


class GradeClassUpdateView (UpdateView):
	model = GradeClass
	template_name = 'system/gradeClass/update.html'
	form_class = GradeClassForm
	success_url = reverse_lazy ('group:list')
	
	def form_valid (self, form):
		messages.success (self.request, f"Group '{form.instance.name}' updated successfully.")
		return super ().form_valid (form)
	
	def get_context_data (self, **kwargs):
		context = super ().get_context_data (**kwargs)  # Use 'super()' to avoid recursion
		# Add the GroupRoleForm to the context
		context ['form_role'] = GradeClassForm ()
		return context


class GradeClassDetailView (DetailView):
	model = GradeClass
	template_name = 'system/gradeClass/details.html'
	context_object_name = 'grade_class'
	
	def get_context_data (self, **kwargs):
		"""Add custom context data."""
		context = super ().get_context_data (**kwargs)
		gradeClass = self.get_object ()
		context ["active_icon"] = ["settings", "block"]
		context ['available_teachers'] = User.objects.filter (Q (user_type="TEACHING")).all ()
		
		# Get all subjects that are not assigned to the grade class
		assigned_subjects = GradeClassSubject.objects.filter (grade_class_id=gradeClass.id)
		assigned_subject_ids = assigned_subjects.values_list ('subject_id', flat=True)
		
		context ['available_subjects'] = Subject.objects.exclude (id__in=assigned_subject_ids)
		return context
	
	def get_queryset (self):
		"""Override to filter queryset based on user permissions."""
		# Example: Filter based on user permissions or other criteria
		return super ().get_queryset ().prefetch_related ('subjects', )


class MyClassDetailView (DetailView):
	model = GradeClass
	template_name = 'school/teachers/myclassdetail.html'
	context_object_name = 'grade_class'
	
	def get_object(self, queryset=None):
		"""Return the GradeClass assigned to the current logged-in class teacher."""
		user = self.request.user
		qs = GradeClass.objects.all()
		# Prefer authenticated user; fallback to session if necessary
		if user and user.is_authenticated:
			obj = qs.filter(class_teacher=user).first()
			if obj:
				return obj
		# Fallback to session user_id if available
		user_id = self.request.session.get('user_id')
		if user_id:
			obj = qs.filter(class_teacher_id=user_id).first()
			if obj:
				return obj
		# If no class assigned, raise 404
		raise Http404("No class is assigned to the current user.")
	
	def get_context_data (self, **kwargs):
		"""Add custom context data."""
		context = super ().get_context_data (**kwargs)
		gradeClass = self.get_object ()
		context ["active_icon"] = ["settings", "block"]
		context ['available_teachers'] = User.objects.filter (Q (user_type="TEACHING")).all ()
		
		# Get all subjects that are not assigned to the grade class
		assigned_subjects = GradeClassSubject.objects.filter (grade_class_id=gradeClass.id)
		assigned_subject_ids = assigned_subjects.values_list ('subject_id', flat=True)
		
		context ['available_subjects'] = Subject.objects.exclude (id__in=assigned_subject_ids)
		return context
	
	def get_queryset (self):
		"""Override to filter queryset based on user permissions."""
		# Example: Filter based on user permissions or other criteria
		return super ().get_queryset ().prefetch_related ('subjects', )


@require_POST
def assign_teacher (request):
	if request.method == 'POST':
		try:
			data = json.loads (request.body)
			subject_id = data.get ('subject_id')
			teacher_id = data.get ('teacher_id')
			grade_class_id = data.get ('gradeClass_id')
			
			# Log the received data for debugging
			logger.debug (
				f"Received data: subject_id={subject_id}, teacher_id={teacher_id}, grade_class_id={grade_class_id}")
			
			if not all ([subject_id, teacher_id, grade_class_id]):
				missing_fields = [field for field, value in {'subject_id': subject_id, 'teacher_id': teacher_id,
					'grade_class_id': grade_class_id}.items () if not value]
				error_message = f"Missing data: {', '.join (missing_fields)}"
				logger.warning (error_message)
				return JsonResponse ({'error': error_message}, status=400)
			
			class_subject = get_object_or_404 (GradeClassSubject, id=subject_id, grade_class_id=grade_class_id)
			teacher = get_object_or_404 (User, id=teacher_id)
			
			class_subject.subject_teacher = teacher
			class_subject.save ()
			
			logger.info (
				f"Teacher {teacher.get_full_name ()} assigned to subject {class_subject.subject.name} in class {class_subject.grade_class.class_name}.")
			
			# Success response with appropriate status code
			return JsonResponse ({'message': 'Teacher assigned successfully'}, status=200)
		
		except json.JSONDecodeError:
			logger.error ("Failed to parse request body as JSON.")
			return JsonResponse ({'error': 'Invalid JSON format.'}, status=400)
		
		except ObjectDoesNotExist as e:
			logger.error (f"Error: {str (e)}")
			return JsonResponse ({'error': 'ClassSubject or Teacher not found.'}, status=404)
		
		except Exception as e:
			logger.error (f"Unexpected error: {str (e)}", exc_info=True)
			return JsonResponse ({'error': 'An error occurred while assigning the teacher.'}, status=500)
	
	else:
		logger.warning ("Invalid request method: expected POST.")
		return JsonResponse ({'error': 'Invalid request method. Only POST requests are allowed.'}, status=405)


@require_POST
def assign_subject (request):
	try:
		data = json.loads (request.body)
		print ("Data: ", data)
		grade_class_id = data.get ('grade_class_id')
		subject_ids = data.get ('subjects')
		
		logger.debug (f"Received data: grade_class_id={grade_class_id}, subjects={subject_ids}")
		
		if not grade_class_id or not subject_ids:
			return JsonResponse ({'error': 'Missing grade_class_id or subjects list.'}, status=400)
		
		created_subjects = []
		for subject_id in subject_ids:
			subject = get_object_or_404 (Subject, id=subject_id)
			
			# Check for duplicates if needed (optional)
			exists = GradeClassSubject.objects.filter (grade_class_id=grade_class_id, subject=subject).exists ()
			if not exists:
				gcs = GradeClassSubject.objects.create (grade_class_id=grade_class_id, subject=subject)
				created_subjects.append (gcs.subject.name)
			else:
				logger.info (f"Subject {subject.name} already assigned to class {grade_class_id}, skipping.")
		
		logger.info (f"Assigned subjects to class {grade_class_id}: {created_subjects}")
		
		return JsonResponse ({'message': 'Subjects assigned successfully.'}, status=200)
	
	except json.JSONDecodeError:
		logger.error ("Failed to parse request body as JSON.")
		return JsonResponse ({'error': 'Invalid JSON format.'}, status=400)
	
	except ObjectDoesNotExist as e:
		logger.error (f"Error: {str (e)}")
		return JsonResponse ({'error': 'Subject or Class not found.'}, status=404)
	
	except Exception as e:
		logger.exception ("Unexpected error occurred during subject assignment.")
		return JsonResponse ({'error': 'An error occurred while assigning subjects.'}, status=500)


@require_POST
def remove_subject (request):
	if request.method == "POST":
		try:
			data = json.loads (request.body)
			print ("Data: ", data)
			subject_id = data.get ('subject_id')
			grade_class_id = data.get ('grade_class_id')
			
			if not subject_id or not grade_class_id:
				return JsonResponse ({'error': 'Both subject_id and grade_class_id are required.'}, status=400)
			
			# Attempt to fetch the GradeClassSubject
			try:
				class_subject = GradeClassSubject.objects.get (grade_class_id=grade_class_id, id=subject_id)
			except GradeClassSubject.DoesNotExist:
				return JsonResponse ({'error': 'Subject assignment not found for this class.'}, status=404)
			
			class_subject.delete ()
			
			return JsonResponse ({'message': 'Subject removed successfully.'}, status=200)
		
		except json.JSONDecodeError:
			return JsonResponse ({'error': 'Invalid JSON format.'}, status=400)
		except Exception as e:
			return JsonResponse ({'error': str (e)}, status=500)
	
	return JsonResponse ({'error': 'Invalid request method. Only POST allowed.'}, status=405)


@require_POST
def assign_class_teacher (request):
	"""Assign a class teacher to a GradeClass if not already assigned elsewhere."""
	try:
		data = json.loads (request.body)
		print ("Data: ", data)
		
		teacher_id = data.get ('teacher_id')
		grade_class_id = data.get ('grade_class_id')
		
		if not teacher_id or not grade_class_id:
			return JsonResponse ({'error': 'Both teacher_id and grade_class_id are required.'}, status=400)
		
		# Get teacher and class
		teacher = get_object_or_404 (User, id=teacher_id)
		grade_class = get_object_or_404 (GradeClass, id=grade_class_id)
		
		# Check if teacher is already assigned to another class
		existing_class = GradeClass.objects.filter (class_teacher=teacher).exclude (id=grade_class.id).first ()
		if existing_class:
			return JsonResponse (
				{'error': f'{teacher.get_full_name ()} is already assigned to {existing_class.class_name}.'},
				status=400)
		
		# Assign and save
		grade_class.class_teacher = teacher
		grade_class.save ()
		
		return JsonResponse ({'message': 'Class teacher assigned successfully.'}, status=200)
	
	except json.JSONDecodeError:
		return JsonResponse ({'error': 'Invalid JSON format.'}, status=400)
	except Exception as e:
		return JsonResponse ({'error': str (e)}, status=500)
