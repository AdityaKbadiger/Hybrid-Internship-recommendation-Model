from django.urls import path
from .views import StudentProfileListCreate, InternshipListCreate, RecommendInternships, index, HybridRecommendationView

urlpatterns = [
    path('home/', index, name='index'), # Frontend URL
    path('student-profiles/', StudentProfileListCreate.as_view(), name='student-profile-list-create'),
    path('internships/', InternshipListCreate.as_view(), name='internship-list-create'),
    # path('recommendations/', RecommendInternships.as_view(), name='internship-recommendations'), # This view can remain for student_id based recommendations if needed, or be removed.
    # path('rule-based-recommendation-input/', RuleBasedRecommendationFromInput.as_view(), name='rule-based-recommendation-input'), # Removed
    # path('ml-based-recommendation-input/', MLBasedRecommendationFromInput.as_view(), name='ml-based-recommendation-input'), # Removed
    path('hybrid-recommendations-input/', HybridRecommendationView.as_view(), name='hybrid-recommendations-input'), # New hybrid endpoint
]
