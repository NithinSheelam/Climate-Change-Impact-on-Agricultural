from django.shortcuts import render
from django.shortcuts import render,redirect
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth import login ,logout,authenticate
from django.contrib.auth.decorators import login_required
from .models import PredictionHistory
from sklearn.neighbors import KNeighborsClassifier
from sklearn.svm import SVC

# Create your views here.
def home(request):
    return render(request,'home.html')


def register(request):
    if request.method == 'POST':
        First_Name = request.POST['name']
        Email = request.POST['email']
        username = request.POST['username']
        password = request.POST['password']
        confirmation_password = request.POST['cnfm_password']
        if password == confirmation_password:
            if User.objects.filter(username=username).exists():
                messages.error(request, 'Username already exists, please choose a different one.')
                return redirect('register')
            else:
                if User.objects.filter(email=Email).exists():
                    messages.error(request, 'Email already exists, please choose a different one.')
                    return redirect('register')
                else:
                    user = User.objects.create_user(
                        username=username,
                        password=password,
                        email=Email,
                        first_name=First_Name,
                    )
                    user.save()
                    return redirect('login')
        else:
            messages.error(request, 'Passwords do not match.')
        return render(request, 'register.html')
    return render(request, 'register.html')

def login_view(request):
    if request.method == "POST":
        username = request.POST.get('username')
        password = request.POST.get('password')
        if User.objects.filter(username=username).exists():
            user=User.objects.get(username=username)
            if user.check_password(password):
                user = authenticate(username=username,password=password)
                if user is not None:
                    login(request,user)
                    messages.success(request,'login successfull')
                    return redirect('/')
                else:
                   messages.error(request,'please check the Password Properly')
                   return redirect('login')
            else:
                messages.error(request,"please check the Password Properly")  
                return redirect('login') 
        else:
            messages.error(request,"username doesn't exist")
            return redirect('login')
    return render(request,'login.html')
# Load and preprocess the dataset
def logout_view(request):
    logout(request)
    return redirect('login')

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression

from sklearn.preprocessing import StandardScaler

import warnings
warnings.filterwarnings('ignore')
import joblib
import os
from sklearn.metrics import precision_score
from sklearn.metrics import recall_score
from sklearn.metrics import f1_score
from sklearn.metrics import accuracy_score,confusion_matrix,classification_report
from catboost import CatBoostClassifier
import pandas as pd
import joblib


@login_required
def prediction(request):
    import pandas as pd
    import joblib
    from django.shortcuts import render

    # Load the trained model and encoders
    clf = joblib.load('model/RandomForestClassifier.pkl')
    encoders = joblib.load('model/label_encoders.pkl')
    target_encoder = joblib.load('model/target_encoder.pkl')

    feature_labels = {
        "Soil_Quality_Index": "Soil Quality Index",
        "Annual_Rainfall_mm": "Annual Rainfall (mm)",
        "Temperature_C": "Temperature (°C)",
        "Irrigation_Level": "Irrigation Level",
        "CO2_Emission_Scenario": "CO2 Emission Scenario",
        "Water_Availability_Index": "Water Availability Index",
        "Fertilizer_Access": "Fertilizer Access",
        "Land_Degradation_Risk": "Land Degradation Risk"
    }

    if request.method == "POST":
        input_data = {}
        for feature in feature_labels:
            value = request.POST.get(feature)
            try:
                input_data[feature] = float(value)
            except ValueError:
                input_data[feature] = value  # Keep categorical as string

        df = pd.DataFrame([input_data])

        # Apply saved encoders to categorical features
        for col, encoder in encoders.items():
            if col in df.columns:
                df[col] = encoder.transform(df[col].astype(str))

        prediction_result = clf.predict(df)[0]
        outcome = target_encoder.inverse_transform([prediction_result])[0]

        # Explainable AI: Identify key drivers and provide simple context
        drivers = []
        if input_data["Temperature_C"] > 25: drivers.append("High Heat")
        if input_data["Temperature_C"] < 10: drivers.append("Cold Stress")
        if input_data["Annual_Rainfall_mm"] < 400: drivers.append("Water Scarcity")
        if input_data["Soil_Quality_Index"] < 0.4: drivers.append("Poor Soil")
        if input_data["Land_Degradation_Risk"] == "High": drivers.append("High Land Damage")
        
        # Simple Language Explanation
        if outcome == "Highly Suitable":
            why = "This land is in great shape! The weather and soil work perfectly together for farming."
            what_to_do = "Keep doing what you're doing. Use normal compost to keep the soil healthy."
            crops = "Wheat, Corn, Rice, and Soybeans."
        elif outcome == "Moderate":
            why = f"The land is okay, but it's held back by {', '.join(drivers) if drivers else 'minor climate issues'}."
            what_to_do = "Try to give the plants extra water and use crop rotation to rest the soil."
            crops = "Barley, Sunflowers, Millet, and Potatoes."
        else:
            why = f"Farming here is very hard right now because of {', '.join(drivers) if drivers else 'harsh conditions'}."
            what_to_do = "The soil needs a lot of help. Consider building greenhouses or planting deep-root trees."
            crops = "Drought-resistant grasses or Salt-tolerant shrubs."

        # Advanced Policy & Research Layer
        from .advanced_ml import ClimateAIStack
        ai_stack = ClimateAIStack()
        
        # Calculate Research Metrics
        vulnerability = ai_stack.calculate_vulnerability_index(input_data, outcome)
        sdgs = ai_stack.get_sdg_alignment(outcome)
        
        # Scenario Simulation (RCP 4.5 vs 8.5)
        rcp_future = "Stable" if input_data["CO2_Emission_Scenario"] == "Low" else "Critical Shift Expected"

        # Save to History (if user is authenticated)
        if request.user.is_authenticated:
            PredictionHistory.objects.create(
                user=request.user,
                soil_quality=input_data["Soil_Quality_Index"],
                rainfall=input_data["Annual_Rainfall_mm"],
                temperature=input_data["Temperature_C"],
                irrigation=input_data["Irrigation_Level"],
                co2_scenario=input_data["CO2_Emission_Scenario"],
                water_index=input_data["Water_Availability_Index"],
                fertilizer=input_data["Fertilizer_Access"],
                degradation=input_data["Land_Degradation_Risk"],
                outcome=outcome,
                vulnerability=vulnerability * 100
            )

        # Generate dynamic map
        from .mapping import generate_suitability_map
        map_image = generate_suitability_map(input_data)

        context = {
            'outcome': outcome, 
            'map_image': map_image,
            'drivers': drivers,
            'why': why,
            'what_to_do': what_to_do,
            'crops': crops,
            'input_data': input_data,
            'vulnerability': vulnerability * 100, # Percentage
            'sdgs': sdgs,
            'rcp_future': rcp_future,
            'map_layers': [
                "Cropland Suitability (RCP 8.5)",
                "Relative Yield Potential (%)",
                "Compounded Climate Risk Index",
                "Regional Uncertainty Variance"
            ]
        }

        return render(request, 'outcome.html', context)

    return render(request, 'prediction.html', {"feature_labels": feature_labels})


from django.db.models.functions import TruncDay, TruncWeek, TruncMonth, TruncQuarter, TruncYear
from django.db.models import Count, Avg

@login_required
def history_view(request):
    history = PredictionHistory.objects.filter(user=request.user).order_by('-timestamp')
    context = {
        'history': history,
    }
    return render(request, 'history.html', context)

@login_required
def analytics_view(request):
    import json
    from django.db.models import Q
    
    def get_stats(trunc_func, date_format):
        """
        Aggregate prediction history data by time period.
        Returns structured data for chart visualization.
        """
        data = PredictionHistory.objects.filter(user=request.user)\
            .annotate(period=trunc_func('timestamp'))\
            .values('period')\
            .annotate(
                count=Count('id'),
                highly_suitable_count=Count('id', filter=Q(outcome='Highly Suitable')),
                moderate_count=Count('id', filter=Q(outcome='Moderate')),
                unsuitable_count=Count('id', filter=Q(outcome='Unsuitable')),
                avg_vulnerability=Avg('vulnerability'),
                avg_temp=Avg('temperature'),
                avg_rainfall=Avg('rainfall'),
                avg_soil=Avg('soil_quality')
            )\
            .order_by('period')
        
        labels = []
        counts = []
        highly_suitable = []
        moderate = []
        unsuitable = []
        vulnerabilities = []
        temps = []
        rainfalls = []
        soils = []

        for d in data:
            if not d['period']:
                labels.append('N/A')
            else:
                labels.append(d['period'].strftime(date_format))
            
            counts.append(d['count'])
            highly_suitable.append(d['highly_suitable_count'])
            moderate.append(d['moderate_count'])
            unsuitable.append(d['unsuitable_count'])
            vulnerabilities.append(float(d['avg_vulnerability']) if d['avg_vulnerability'] else 0)
            temps.append(float(d['avg_temp']) if d['avg_temp'] else 0)
            rainfalls.append(float(d['avg_rainfall']) if d['avg_rainfall'] else 0)
            soils.append(float(d['avg_soil']) if d['avg_soil'] else 0)
                
        return {
            'labels': json.dumps(labels),
            'counts': json.dumps(counts),
            'highly_suitable': json.dumps(highly_suitable),
            'moderate': json.dumps(moderate),
            'unsuitable': json.dumps(unsuitable),
            'vulnerabilities': json.dumps(vulnerabilities),
            'temps': json.dumps(temps),
            'rainfalls': json.dumps(rainfalls),
            'soils': json.dumps(soils)
        }

    # Generate data for all time periods
    daily = get_stats(TruncDay, '%Y-%m-%d')
    weekly = get_stats(TruncWeek, '%Y-W%U')
    monthly = get_stats(TruncMonth, '%Y-%m')
    yearly = get_stats(TruncYear, '%Y')

    # Summary Metrics
    total_simulations = PredictionHistory.objects.filter(user=request.user).count()
    highly_suitable_count = PredictionHistory.objects.filter(user=request.user, outcome='Highly Suitable').count()
    success_rate = (highly_suitable_count / total_simulations * 100) if total_simulations > 0 else 0
    
    avg_vuln_total = PredictionHistory.objects.filter(user=request.user).aggregate(Avg('vulnerability'))['vulnerability__avg'] or 0

    # Outcome Distribution with Fixed Order for Colors
    outcome_order = ['Highly Suitable', 'Moderate', 'Unsuitable']
    ordered_outcomes = []
    ordered_counts = []
    
    distribution_query = PredictionHistory.objects.filter(user=request.user)\
        .values('outcome')\
        .annotate(count=Count('outcome'))
    
    query_map = {d['outcome']: d['count'] for d in distribution_query}
    
    for label in outcome_order:
        if label in query_map:
            ordered_outcomes.append(label)
            ordered_counts.append(query_map[label])
    
    # Add any other unexpected outcomes
    for label, count in query_map.items():
        if label not in outcome_order:
            ordered_outcomes.append(label)
            ordered_counts.append(count)

    context = {
        'daily': daily,
        'weekly': weekly,
        'monthly': monthly,
        'yearly': yearly,
        'outcome_distribution': {
            'labels': json.dumps(ordered_outcomes),
            'counts': json.dumps(ordered_counts)
        },
        'stats': {
            'total_count': int(total_simulations),
            'success_rate': round(float(success_rate), 1),
            'avg_vulnerability': round(float(avg_vuln_total), 1)
        }
    }
    return render(request, 'analytics.html', context)


@login_required
def viz_lab(request):
    """
    Next-Gen Visualization Lab: Handle interactive What-if simulations and 
    scenario comparisons via AJAX or dynamic UI parameters.
    """
    feature_labels = {
        "Soil_Quality_Index": "Soil Quality",
        "Annual_Rainfall_mm": "Rainfall",
        "Temperature_C": "Temperature",
        "Water_Availability_Index": "Water Access"
    }
    
    categorical_features = {
        "CO2_Emission_Scenario": {"label": "CO2 Scenario", "options": ["Low", "Medium", "High"]},
        "Irrigation_Level": {"label": "Irrigation Level", "options": ["Low", "Medium", "High"]},
        "Fertilizer_Access": {"label": "Fertilizer Access", "options": ["Poor", "Moderate", "Good"]},
        "Land_Degradation_Risk": {"label": "Degradation Risk", "options": ["Low", "Moderate", "High"]}
    }
    
    # Default values for the simulation lab
    defaults = {
        "Temperature_C": 18.5,
        "Annual_Rainfall_mm": 750,
        "Soil_Quality_Index": 0.65,
        "Water_Availability_Index": 0.60,
        "CO2_Emission_Scenario": "Medium",
        "Irrigation_Level": "Medium",
        "Fertilizer_Access": "Moderate",
        "Land_Degradation_Risk": "Moderate"
    }
    
    return render(request, 'viz_lab.html', {
        "feature_labels": feature_labels,
        "categorical_features": categorical_features,
        "defaults": defaults
    })


@login_required
def detail_history(request, id):
    record = PredictionHistory.objects.get(id=id, user=request.user)
    
    # Reconstruct input_data for mapping and logic
    input_data = {
        "Soil_Quality_Index": record.soil_quality,
        "Annual_Rainfall_mm": record.rainfall,
        "Temperature_C": record.temperature,
        "Irrigation_Level": record.irrigation,
        "CO2_Emission_Scenario": record.co2_scenario,
        "Water_Availability_Index": record.water_index,
        "Fertilizer_Access": record.fertilizer,
        "Land_Degradation_Risk": record.degradation
    }

    # Reconstruct Explainable AI context
    drivers = []
    if input_data["Temperature_C"] > 25: drivers.append("High Heat")
    if input_data["Annual_Rainfall_mm"] < 400: drivers.append("Water Scarcity")
    if input_data["Soil_Quality_Index"] < 0.4: drivers.append("Poor Soil")
    if input_data["Land_Degradation_Risk"] == "High": drivers.append("High Land Damage")

    if record.outcome == "Highly Suitable":
        why = "This land is in great shape! The weather and soil work perfectly together."
        what_to_do = "Keep doing what you're doing. Use normal compost."
        crops = "Wheat, Corn, Rice, and Soybeans."
    elif record.outcome == "Moderate":
        why = f"The land is okay, but it's held back by {', '.join(drivers) if drivers else 'minor climate issues'}."
        what_to_do = "Try to give the plants extra water and use crop rotation."
        crops = "Barley, Sunflowers, Millet, and Potatoes."
    else:
        why = f"Farming here is very hard right now because of {', '.join(drivers) if drivers else 'harsh conditions'}."
        what_to_do = "The soil needs a lot of help. Consider building greenhouses."
        crops = "Drought-resistant grasses or Salt-tolerant shrubs."

    # Generate Map
    from .mapping import generate_suitability_map
    map_image = generate_suitability_map(input_data)

    from .advanced_ml import ClimateAIStack
    ai_stack = ClimateAIStack()
    sdgs = ai_stack.get_sdg_alignment(record.outcome)
    rcp_future = "Stable" if input_data["CO2_Emission_Scenario"] == "Low" else "Critical Shift Expected"

    context = {
        'outcome': record.outcome,
        'map_image': map_image,
        'drivers': drivers,
        'why': why,
        'what_to_do': what_to_do,
        'crops': crops,
        'input_data': input_data,
        'vulnerability': record.vulnerability,
        'sdgs': sdgs,
        'rcp_future': rcp_future,
        'is_history': True,
        'map_layers': [
            "Cropland Suitability (RCP 8.5)",
            "Relative Yield Potential (%)",
            "Compounded Climate Risk Index",
            "Regional Uncertainty Variance"
        ]
    }
    return render(request, 'outcome.html', context)




@login_required
def delete_prediction(request, id):
    try:
        record = PredictionHistory.objects.get(id=id, user=request.user)
        record.delete()
        messages.success(request, 'Prediction record deleted successfully.')
    except PredictionHistory.DoesNotExist:
        messages.error(request, 'Record not found.')
    
    return redirect('history')


from django.core.files.storage import default_storage
le=LabelEncoder()
dataloaded=False
global X_train,X_test,y_train,y_test
global df
@login_required
def Upload_data(request):
    load=True
    global df,dataloaded
    global X_train,X_test,y_train,y_test
    if request.method == 'POST' and request.FILES.get('file'):
        uploaded_file = request.FILES['file']
        file_path = default_storage.save(uploaded_file.name, uploaded_file)
        df=pd.read_csv(default_storage.path(file_path))
        le=LabelEncoder()
        categorical_cols = ['Irrigation_Level', 'CO2_Emission_Scenario', 'Fertilizer_Access', 'Land_Degradation_Risk']
        encoders = {}

        for col in categorical_cols:
            le = LabelEncoder()
            df[col] = le.fit_transform(df[col])
            encoders[col] = le
        

        sns.set(style="darkgrid")  # Set the style of the plot
        plt.figure(figsize=(8, 6))  # Set the figure size
        ax = sns.countplot(x='Land_Suitability', data=df)
        plt.title("Count Plot")  # Add a title to the plot
        plt.xlabel("Categories")  # Add label to x-axis
        plt.ylabel("Count")  # Add label to y-axis
        # Annotate each bar with its count value
        for p in ax.patches:
            ax.annotate(f'{p.get_height()}', (p.get_x() + p.get_width() / 2., p.get_height()),
                        ha='center', va='center', fontsize=10, color='black', xytext=(0, 5),
                        textcoords='offset points')
        plt.xticks(rotation=90)
        # plt.show()
        x=df.iloc[:,1:-1]
        y=df.iloc[:,-1]
        target_encoder = LabelEncoder()
        y = target_encoder.fit_transform(y)
        joblib.dump(encoders, 'model/label_encoders.pkl')
        joblib.dump(target_encoder, 'model/target_encoder.pkl')
        X_train,X_test,y_train,y_test= train_test_split(x,y,test_size=0.20,random_state=42)
        default_storage.delete(file_path)
        outdata=df.head(100)
        dataloaded=True
        return render(request,'train.html',{'temp':outdata.to_html()})
    return render(request,'train.html',{'upload':load})
labels=['Unsuitable', 'Moderate', 'Highly Suitable']
#defining global variables to store accuracy and other metrics
precision = []
recall = []
fscore = []
accuracy = []
def calculateMetrics(algorithm, testY,predict):
    testY = testY.astype('int')
    predict = predict.astype('int')
    p = precision_score(testY, predict,average='macro') * 100
    r = recall_score(testY, predict,average='macro') * 100
    f = f1_score(testY, predict,average='macro') * 100
    a = accuracy_score(testY,predict)*100 
    accuracy.append(a)
    precision.append(p)
    recall.append(r)
    fscore.append(f)
    print(algorithm+' Accuracy    : '+str(a))
    print(algorithm+' Precision   : '+str(p))
    print(algorithm+' Recall      : '+str(r))
    print(algorithm+' FSCORE      : '+str(f))
    report=classification_report(predict, testY,target_names=labels)
    print('\n',algorithm+" classification report\n",report)
    conf_matrix = confusion_matrix(testY, predict) 
    plt.figure(figsize =(5, 5)) 
    ax = sns.heatmap(conf_matrix, xticklabels = labels, yticklabels = labels, annot = True, cmap="Blues" ,fmt ="g");
    ax.set_ylim([0,len(labels)])
    plt.title(algorithm+" Confusion matrix") 
    plt.ylabel('True class') 
    plt.xlabel('Predicted class') 
    # plt.show()
    
@login_required
def RFC(request):
    if dataloaded == False:
        return redirect('upload')
    
    model_path = 'model/RandomForestClassifier.pkl'
    os.makedirs('model', exist_ok=True)

    if os.path.exists(model_path):
        # Load the trained model from the file
        rf = joblib.load(model_path)
        print("RandomForestClassifier model loaded successfully.")
        predict = rf.predict(X_test)
        calculateMetrics("RandomForestClassifier", predict, y_test)
    else:
        # Train the model (assuming X_train and y_train are defined)
        rf = RandomForestClassifier()
        rf.fit(X_train, y_train)
        # Save the trained model to a file
        joblib.dump(rf, model_path)
        print("RandomForestClassifier model saved successfully.")
        predict = rf.predict(X_test)
        calculateMetrics("RandomForestClassifier", predict, y_test)

    return render(request, 'train.html',
                  {'algorithm': 'Random Forest Classifier',
                   'accuracy': accuracy[-1],
                   'precision': precision[-1],
                   'recall': recall[-1],
                   'fscore': fscore[-1]})

@login_required
def KNN(request):
    if dataloaded == False:
        return redirect('upload')
    
    # Flatten input if it's 3D
    if len(X_train.shape) == 3:
        X_train_reshaped = X_train.reshape(X_train.shape[0], -1)
        X_test_reshaped = X_test.reshape(X_test.shape[0], -1)
    else:
        X_train_reshaped = X_train
        X_test_reshaped = X_test

    model_path = 'model/KNNClassifier.pkl'
    os.makedirs('model', exist_ok=True)

    if os.path.exists(model_path):
        knn = joblib.load(model_path)
        print("KNN model loaded successfully.")
    else:
        knn = KNeighborsClassifier(n_neighbors=5)
        knn.fit(X_train_reshaped, y_train)
        joblib.dump(knn, model_path)
        print("KNN model saved successfully.")
    
    predict = knn.predict(X_test_reshaped)
    calculateMetrics("KNN", predict, y_test)

    return render(request, 'train.html',
                  {'algorithm': 'K-Nearest Neighbors (KNN)',
                   'accuracy': accuracy[-1],
                   'precision': precision[-1],
                   'recall': recall[-1],
                   'fscore': fscore[-1]})

@login_required
def SVM(request):
    if dataloaded == False:
        return redirect('upload')

    # Ensure the model directory exists
    model_path = 'model/SVM_model.pkl'
    os.makedirs('model', exist_ok=True)

    if os.path.exists(model_path):
        # Load the trained SVM model
        svm = joblib.load(model_path)
        print("SVM model loaded successfully.")
    else:
        # Train the SVM model
        svm = SVC(kernel='rbf', probability=True)  # Can use 'linear', 'poly', etc.
        svm.fit(X_train, y_train)
        joblib.dump(svm, model_path)
        print("SVM model saved successfully.")
    
    predict = svm.predict(X_test)
    calculateMetrics("SVM", predict, y_test)

    return render(request, 'train.html',
                  {'algorithm': 'Support Vector Machine (SVM)',
                   'accuracy': accuracy[-1],
                   'precision': precision[-1],
                   'recall': recall[-1],
                   'fscore': fscore[-1]})
