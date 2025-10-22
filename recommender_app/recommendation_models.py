import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import OneHotEncoder
from sklearn.impute import SimpleImputer # For handling potential NaN in features
import joblib
import os

class RuleBasedRecommender:
    def recommend(self, student_profile, internships):
        recommended = []
        student_skills = set(student_profile.skills)

        for internship in internships:
            # Rule 1: Education match
            education_match = (student_profile.education.lower() == internship.required_education.lower())

            # Rule 2: Skill overlap (at least one common skill)
            internship_skills = set(internship.required_skills)
            skill_overlap = bool(student_skills.intersection(internship_skills))

            # Rule 3: Location match
            location_match = (student_profile.location.lower() == internship.location.lower())

            # Rule 4: Consider student preferences (this is a placeholder and can be expanded)
            # For example, if student_profile.preferences is {'domain': 'AI', 'type': 'paid'}
            preferences_match = True # Default to true, implement specific preference matching below
            if student_profile.preferences:
                # Example: Check for 'domain' preference
                if 'domain' in student_profile.preferences and student_profile.preferences['domain'].lower() not in internship.description.lower():
                    preferences_match = False
                # Add more preference matching logic here

            if education_match and skill_overlap and location_match and preferences_match:
                recommended.append(internship)
        return recommended

class MLBasedRecommender:
    MODEL_DIR = 'ml_models'
    MODEL_PATH = os.path.join(MODEL_DIR, 'random_forest_model.joblib')
    TFIDF_VECTORIZER_PATH = os.path.join(MODEL_DIR, 'tfidf_vectorizer.joblib')
    EDUCATION_ENCODER_PATH = os.path.join(MODEL_DIR, 'education_encoder.joblib')
    LOCATION_ENCODER_PATH = os.path.join(MODEL_DIR, 'location_encoder.joblib')

    def __init__(self):
        self.model = None
        self.tfidf_vectorizer = None
        self.education_encoder = None
        self.location_encoder = None
        self.feature_imputer = None # To handle unseen categories during prediction
        self.load_model_and_transformers()

    def _preprocess_text_skills(self, skills_list):
        # Text cleaning and tokenization for skills (simple join for now, can be expanded)
        return [" ".join(skills).lower() for skills in skills_list]

    def _encode_categorical_features(self, categories_data, encoder, fit_new=False):
        if fit_new:
            encoded_features = encoder.fit_transform(categories_data.reshape(-1, 1))
        else:
            # Handle unseen categories during transformation by ignoring them and returning zeros
            try:
                encoded_features = encoder.transform(categories_data.reshape(-1, 1))
            except ValueError:
                # If unseen categories are encountered, create a DataFrame of zeros
                # with the same number of columns as the fitted encoder
                num_cols = len(encoder.get_feature_names_out())
                encoded_features = pd.DataFrame(0, index=range(len(categories_data)), columns=range(num_cols))
        return encoded_features

    def _combine_features(self, *features_arrays):
        # Concatenate all feature arrays into a single DataFrame or sparse matrix
        if not features_arrays: # Handle empty case
            return pd.DataFrame()
        combined = pd.concat([pd.DataFrame(arr.toarray() if hasattr(arr, 'toarray') else arr) for arr in features_arrays], axis=1)
        return combined

    def _create_synthetic_data(self, num_samples=100):
        # Create synthetic data to train the model, as we don't have a real dataset yet.
        # In a real scenario, you'd fetch this from your database or a CSV.
        data = []
        education_levels = ['High School', 'Bachelor', 'Master', 'PhD']
        locations = ['Delhi', 'Mumbai', 'Bangalore', 'Chennai', 'Hyderabad', 'Pune']
        all_skills = ['Python', 'Java', 'Web Development', 'Data Analysis', 'Machine Learning', 'SQL', 'Cloud', 'React', 'Django', 'Node.js']

        for i in range(num_samples):
            student_edu = education_levels[i % len(education_levels)]
            internship_edu = education_levels[(i + 1) % len(education_levels)]

            student_loc = locations[i % len(locations)]
            internship_loc = locations[(i + 2) % len(locations)]

            student_skills = list(set([all_skills[j % len(all_skills)] for j in range(i, i + 3)]))
            internship_skills = list(set([all_skills[j % len(all_skills)] for j in range(i + 1, i + 4)]))
            
            # Simulate a match target: 1 if similar, 0 otherwise
            target = 1 if (student_edu == internship_edu and student_loc == internship_loc and set(student_skills).intersection(internship_skills)) else 0

            data.append({
                'student_education': student_edu,
                'student_skills': student_skills,
                'student_location': student_loc,
                'internship_required_education': internship_edu,
                'internship_required_skills': internship_skills,
                'internship_location': internship_loc,
                'target': target
            })
        return pd.DataFrame(data)

    def _train_model(self, student_profiles=None, internships=None):
        os.makedirs(self.MODEL_DIR, exist_ok=True)

        if student_profiles is None or internships is None:
            # Use synthetic data for initial training if no real data is provided
            df = self._create_synthetic_data()
            student_education_data = df['student_education']
            student_location_data = df['student_location']
            student_skills_data = df['student_skills']
            internship_education_data = df['internship_required_education']
            internship_location_data = df['internship_location']
            internship_skills_data = df['internship_required_skills']
            y = df['target']
        else:
            # Prepare data from actual Django models
            data = []
            for student in student_profiles:
                for internship in internships:
                    data.append({
                        'student_education': student.education,
                        'student_skills': student.skills,
                        'student_location': student.location,
                        'internship_required_education': internship.required_education,
                        'internship_required_skills': internship.required_skills,
                        'internship_location': internship.location,
                        'target': 1 if (
                            student.education.lower() == internship.required_education.lower() and
                            set(student.skills).intersection(internship.required_skills) and
                            student.location.lower() == internship.location.lower()
                        ) else 0 # Simplified target for demonstration
                    })
            df = pd.DataFrame(data)
            if df.empty:
                print("No data to train the ML model.")
                return

            student_education_data = df['student_education']
            student_location_data = df['student_location']
            student_skills_data = df['student_skills']
            internship_education_data = df['internship_required_education']
            internship_location_data = df['internship_location']
            internship_skills_data = df['internship_required_skills']
            y = df['target']

        # Fit TF-IDF Vectorizer for skills
        all_skills_text = self._preprocess_text_skills(student_skills_data.tolist() + internship_skills_data.tolist())
        self.tfidf_vectorizer = TfidfVectorizer().fit(all_skills_text)
        joblib.dump(self.tfidf_vectorizer, self.TFIDF_VECTORIZER_PATH)

        # Fit OneHotEncoder for education and location
        all_education = pd.concat([student_education_data, internship_education_data]).unique()
        self.education_encoder = OneHotEncoder(handle_unknown='ignore', sparse_output=False).fit(all_education.reshape(-1, 1))
        joblib.dump(self.education_encoder, self.EDUCATION_ENCODER_PATH)

        all_locations = pd.concat([student_location_data, internship_location_data]).unique()
        self.location_encoder = OneHotEncoder(handle_unknown='ignore', sparse_output=False).fit(all_locations.reshape(-1, 1))
        joblib.dump(self.location_encoder, self.LOCATION_ENCODER_PATH)

        # Feature Engineering for training data
        student_skills_vec = self.tfidf_vectorizer.transform(self._preprocess_text_skills(student_skills_data.tolist()))
        internship_skills_vec = self.tfidf_vectorizer.transform(self._preprocess_text_skills(internship_skills_data.tolist()))
        skill_similarity = [cosine_similarity(s.reshape(1, -1), i.reshape(1, -1))[0][0] for s, i in zip(student_skills_vec, internship_skills_vec)]

        student_education_encoded = self._encode_categorical_features(student_education_data.values, self.education_encoder)
        internship_education_encoded = self._encode_categorical_features(internship_education_data.values, self.education_encoder)
        education_features = pd.DataFrame(student_education_encoded) * pd.DataFrame(internship_education_encoded) # Element-wise product for match

        student_location_encoded = self._encode_categorical_features(student_location_data.values, self.location_encoder)
        internship_location_encoded = self._encode_categorical_features(internship_location_data.values, self.location_encoder)
        location_features = pd.DataFrame(student_location_encoded) * pd.DataFrame(internship_location_encoded) # Element-wise product for match

        X = self._combine_features(pd.DataFrame(skill_similarity), education_features, location_features)
        
        # Impute any NaN values that might arise from unseen categories handled by OneHotEncoder
        self.feature_imputer = SimpleImputer(strategy='constant', fill_value=0)
        X_imputed = self.feature_imputer.fit_transform(X)

        self.model = RandomForestClassifier(random_state=42)
        self.model.fit(X_imputed, y)
        joblib.dump(self.model, self.MODEL_PATH)
        print("ML model and transformers trained and saved.")

    def load_model_and_transformers(self):
        if os.path.exists(self.MODEL_PATH):
            self.model = joblib.load(self.MODEL_PATH)
            self.tfidf_vectorizer = joblib.load(self.TFIDF_VECTORIZER_PATH)
            self.education_encoder = joblib.load(self.EDUCATION_ENCODER_PATH)
            self.location_encoder = joblib.load(self.LOCATION_ENCODER_PATH)
            self.feature_imputer = joblib.load(os.path.join(self.MODEL_DIR, 'feature_imputer.joblib')) # Load imputer
            print("ML model and transformers loaded.")
        else:
            print("No saved ML model found. Training a new one...")
            self._train_model() # Train if no model is found

    def recommend(self, student_profile_obj, all_internships):
        if not self.model or not self.tfidf_vectorizer or not self.education_encoder or not self.location_encoder:
            print("ML model or transformers not loaded/trained. Retraining...")
            self._train_model() # Attempt to train if not ready
            if not self.model:
                return [] # If training still fails, return empty
        
        data_for_prediction = []
        for internship in all_internships:
            data_for_prediction.append({
                'student_education': student_profile_obj.education,
                'student_skills': student_profile_obj.skills,
                'student_location': student_profile_obj.location,
                'internship_required_education': internship.required_education,
                'internship_required_skills': internship.required_skills,
                'internship_location': internship.location,
                'internship_obj': internship # Keep object reference
            })
        
        if not data_for_prediction:
            return []

        df_predict = pd.DataFrame(data_for_prediction)

        # Preprocess for prediction
        student_skills_vec_predict = self.tfidf_vectorizer.transform(self._preprocess_text_skills(df_predict['student_skills'].tolist()))
        internship_skills_vec_predict = self.tfidf_vectorizer.transform(self._preprocess_text_skills(df_predict['internship_required_skills'].tolist()))
        skill_similarity_predict = [cosine_similarity(s.reshape(1, -1), i.reshape(1, -1))[0][0] for s, i in zip(student_skills_vec_predict, internship_skills_vec_predict)]

        student_education_encoded_predict = self._encode_categorical_features(df_predict['student_education'].values, self.education_encoder)
        internship_education_encoded_predict = self._encode_categorical_features(df_predict['internship_required_education'].values, self.education_encoder)
        education_features_predict = pd.DataFrame(student_education_encoded_predict) * pd.DataFrame(internship_education_encoded_predict)

        student_location_encoded_predict = self._encode_categorical_features(df_predict['student_location'].values, self.location_encoder)
        internship_location_encoded_predict = self._encode_categorical_features(df_predict['internship_location'].values, self.location_encoder)
        location_features_predict = pd.DataFrame(student_location_encoded_predict) * pd.DataFrame(internship_location_encoded_predict)

        X_predict = self._combine_features(pd.DataFrame(skill_similarity_predict), education_features_predict, location_features_predict)
        
        # Impute any NaN values using the fitted imputer
        X_predict_imputed = self.feature_imputer.transform(X_predict)

        probabilities = self.model.predict_proba(X_predict_imputed)[:, 1]
        df_predict['probability'] = probabilities

        threshold = 0.5
        recommended_df = df_predict[df_predict['probability'] >= threshold].sort_values(by='probability', ascending=False)
        
        return [row.internship_obj for index, row in recommended_df.iterrows()]
