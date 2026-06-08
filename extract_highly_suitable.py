import pandas as pd
df = pd.read_csv('climate_agriculture_high_accuracy_dataset.csv')
highly_suitable = df[df['Land_Suitability'] == 'Highly Suitable'].head(10)
print(highly_suitable.to_string())
