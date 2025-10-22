from django.shortcuts import render
from rest_framework import generics
from rest_framework.views import APIView
from rest_framework.response import Response
from .models import StudentProfile, Internship
from .serializers import StudentProfileSerializer, InternshipSerializer

# Placeholder for recommendation models
from .recommendation_models import RuleBasedRecommender, MLBasedRecommender

# Create your views here.
def index(request):
    return render(request, "recommender_app/index.html")

class StudentProfileListCreate(generics.ListCreateAPIView):
    queryset = StudentProfile.objects.all()
    serializer_class = StudentProfileSerializer

class InternshipListCreate(generics.ListCreateAPIView):
    queryset = Internship.objects.all()
    serializer_class = InternshipSerializer

class RecommendInternships(APIView):
    def post(self, request, *args, **kwargs):
        student_id = request.data.get('student_id')
        recommendation_type = request.data.get('recommendation_type', 'rule_based') # Default to rule-based

        try:
            student_profile = StudentProfile.objects.get(id=student_id)
        except StudentProfile.DoesNotExist:
            return Response({'error': 'Student profile not found'}, status=404)

        all_internships = Internship.objects.all()
        recommended_internships = []

        if recommendation_type == 'rule_based':
            recommender = RuleBasedRecommender()
            recommended_internships = recommender.recommend(student_profile, all_internships)
        elif recommendation_type == 'ml_based':
            recommender = MLBasedRecommender() # Assuming MLBasedRecommender is trained elsewhere
            recommended_internships = recommender.recommend(student_profile, all_internships)
        else:
            return Response({'error': 'Invalid recommendation type'}, status=400)

        serializer = InternshipSerializer(recommended_internships, many=True)
        return Response(serializer.data)


class RuleBasedRecommendationFromInput(APIView):
    def post(self, request, *args, **kwargs):
        # Predefined options
        EDUCATION_OPTIONS = ['High School', 'Bachelor', 'Master', 'PhD']
        SKILL_OPTIONS = ['Python', 'Java', 'Web Development', 'Data Analysis', 'Machine Learning']
        LOCATION_OPTIONS = ['Delhi', 'Mumbai', 'Bangalore', 'Chennai', 'Hyderabad']

        # Get inputs from request
        education_input = request.data.get('education')
        skills_input = request.data.get('skills')  # Expecting a list of skills
        location_input = request.data.get('location')

        # Validate inputs against predefined options
        if education_input not in EDUCATION_OPTIONS:
            return Response({'error': f'Invalid education: {education_input}. Must be one of {EDUCATION_OPTIONS}'}, status=400)
        
        if not isinstance(skills_input, list) or not all(skill in SKILL_OPTIONS for skill in skills_input):
            return Response({'error': f'Invalid skills: {skills_input}. Must be a list of skills from {SKILL_OPTIONS}'}, status=400)
        
        if location_input not in LOCATION_OPTIONS:
            return Response({'error': f'Invalid location: {location_input}. Must be one of {LOCATION_OPTIONS}'}, status=400)
        
        # Retrieve all internships
        all_internships = Internship.objects.all()
        matched_internships = []

        for internship in all_internships:
            education_match = False
            skill_match = False
            location_match = False

            # Education Level Match
            if education_input.lower() == internship.required_education.lower():
                education_match = True

            # Skill Compatibility Match (all input skills must be present in internship required skills)
            if all(skill.lower() in [s.lower() for s in internship.required_skills] for skill in skills_input):
                skill_match = True
            
            # Location Match
            if location_input.lower() == internship.location.lower():
                location_match = True

            if education_match and skill_match and location_match:
                matched_internships.append(internship)
        
        serializer = InternshipSerializer(matched_internships, many=True)
        return Response(serializer.data)


class MLBasedRecommendationFromInput(APIView):
    def post(self, request, *args, **kwargs):
        education_input = request.data.get('education')
        skills_input = request.data.get('skills', []) # Expecting a list of skills
        location_input = request.data.get('location')

        if not education_input or not skills_input or not location_input:
            return Response({'error': 'Education, skills, and location are required.'}, status=400)

        # Create a dummy StudentProfile object from input for the ML model
        # In a real application, you might save this profile or retrieve an existing one
        class DummyStudentProfile:
            def __init__(self, education, skills, location):
                self.education = education
                self.skills = skills
                self.location = location
                self.preferences = {}
                self.id = 'dummy_student' # Assign a dummy ID

        dummy_student_profile = DummyStudentProfile(education_input, skills_input, location_input)

        # Get all internships to recommend from
        all_internships = Internship.objects.all()

        recommender = MLBasedRecommender()
        recommended_internships = recommender.recommend(dummy_student_profile, all_internships)

        serializer = InternshipSerializer(recommended_internships, many=True)
        return Response(serializer.data)


class HybridRecommendationView(APIView):
    def post(self, request, *args, **kwargs):
        education_input = request.data.get('education')
        skills_input = request.data.get('skills', [])  # Expecting a list of skills
        location_input = request.data.get('location')

        if not education_input or not skills_input or not location_input:
            return Response({'error': 'Education, skills, and location are required.'}, status=400)

        # Predefined options for the rule-based model
        EDUCATION_OPTIONS = ['High School', 'Bachelor', 'Master', 'PhD']
        SKILL_OPTIONS = ['Python', 'Java', 'Web Development', 'Data Analysis', 'Machine Learning']
        LOCATION_OPTIONS = ['Delhi', 'Mumbai', 'Bangalore', 'Chennai', 'Hyderabad']

        # Check if all inputs match predefined dropdown options
        is_rule_based_compatible = (
            education_input in EDUCATION_OPTIONS and
            all(skill in SKILL_OPTIONS for skill in skills_input) and
            location_input in LOCATION_OPTIONS
        )

        recommended_internships = []
        model_used = ""
        all_internships = Internship.objects.all()

        if is_rule_based_compatible:
            model_used = "Rule-Based Model"
            # Create a dummy StudentProfile object for the RuleBasedRecommender
            # This avoids duplicating the logic from RuleBasedRecommendationFromInput
            class DummyStudentProfileForRuleBased:
                def __init__(self, education, skills, location):
                    self.education = education
                    self.skills = skills
                    self.location = location
                    self.preferences = {}

            dummy_student_profile = DummyStudentProfileForRuleBased(education_input, skills_input, location_input)
            recommender = RuleBasedRecommender()
            recommended_internships = recommender.recommend(dummy_student_profile, all_internships)
        else:
            model_used = "ML-Based Model (Random Forest)"
            # Create a dummy StudentProfile object from input for the ML model
            class DummyStudentProfileForML:
                def __init__(self, education, skills, location):
                    self.education = education
                    self.skills = skills
                    self.location = location
                    self.preferences = {}
                    self.id = 'dummy_student'  # Assign a dummy ID for ML model

            dummy_student_profile = DummyStudentProfileForML(education_input, skills_input, location_input)
            recommender = MLBasedRecommender()
            recommended_internships = recommender.recommend(dummy_student_profile, all_internships)

        serializer = InternshipSerializer(recommended_internships, many=True)
        return Response({
            'model_used': model_used,
            'recommendations': serializer.data
        })


def index(request):
    return render(request, 'recommender_app/index.html')
