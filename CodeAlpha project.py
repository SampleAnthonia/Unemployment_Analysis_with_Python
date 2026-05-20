import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
data = pd.read_csv(r'c:\Users\user\Downloads\Unemployment in India.csv')
print(data.head())
print(data.shape)
print(data.columns)

#DATA CLEANING 
#Remove the spaces before the column heads
data.columns = data.columns.str.strip()
print(data.dtypes)
data['Date']= pd.to_datetime(data['Date'].str.strip(), format='%d-%m-%Y')

print(data.isnull().sum())
print(data.dropna(subset=['Estimated Unemployment Rate (%)'], inplace=True))
print(data.isnull().sum()) # to check if there are still missing values

#Explore the data
print(data.describe())
print(data['Region'].unique())
print('The date ranges from:', data['Date'].min(), 'To', data['Date'].max())

#VISUALIZATIONS

# Extra columns
data['Month'] = data['Date'].dt.month
data['Year'] = data['Date'].dt.year
data['Month_Name'] = data['Date'].dt.strftime('%b')
#1 Plot 1...Unemployment Rate over Time
national =data.groupby('Date')['Estimated Unemployment Rate (%)'].mean().reset_index()

plt.plot(national['Date'], national['Estimated Unemployment Rate (%)'], color = 'steelblue', linewidth=2.5, marker='o',markersize=5)

plt.axvspan(pd.Timestamp('2020-03-01'), pd.Timestamp('2020-06-30'), color='red', alpha=0.2, label='Covid-19 Period (Mar-Jun 2020)')
plt.axvline(pd.Timestamp('2020-03-01'), color='red', linestyle='--', linewidth=1.5, label='Covid Start')
plt.title('Unemployment Rate Over Time (National Average)')
plt.xlabel('Date')
plt.ylabel('Unemployment Rate (%)')
plt.legend()
plt.tight_layout()
plt.show()

#2 Plot 2...Covid-19 Impact: Pre vs During
def label_period(date):
    if date < pd.Timestamp('2020-03-01'):
        return 'Pre-Covid\n(May 2019 – Feb 2020)'
    else:
        return 'During Covid\n(Mar – Jun 2020)'

data['Covid_Period'] = data['Date'].apply(label_period)

period_avg = data.groupby('Covid_Period')['Estimated Unemployment Rate (%)'].mean()

plt.figure(figsize=(8, 5))
colors = ['#2ecc71', '#e74c3c']
bars = plt.bar(period_avg.index, period_avg.values,
               color=colors, edgecolor='black', width=0.4)

for bar, val in zip(bars, period_avg.values):
    plt.text(bar.get_x() + bar.get_width()/2,
             bar.get_height() + 0.3,
             f"{val:.2f}%", ha='center', fontweight='bold', fontsize=12)

plt.title("Covid-19 Impact on Unemployment Rate")
plt.ylabel("Average Unemployment Rate (%)")
plt.tight_layout()
plt.savefig("plot2_covid_impact.png", dpi=150)
plt.show()

print("\n=== COVID-19 IMPACT ===")
print(period_avg)

# ============================================================
# 5. PLOT 3 — All Regions Ranked
# ============================================================
region_avg = data.groupby('Region')['Estimated Unemployment Rate (%)'].mean().sort_values(ascending=False)

plt.figure(figsize=(16, 6))
region_avg.plot(kind='bar', color='tomato', edgecolor='black')
plt.title("Average Unemployment Rate by Region")
plt.xlabel("Region")
plt.ylabel("Average Unemployment Rate (%)")
plt.xticks(rotation=45, ha='right')
plt.tight_layout()
plt.savefig("plot3_all_regions.png", dpi=150)
plt.show()

print("\n=== TOP 5 HIGHEST ===")
print(region_avg.head())
print("\n=== TOP 5 LOWEST ===")
print(region_avg.tail())

# ============================================================
# 6. PLOT 4 — Rural vs Urban Over Time
# ============================================================
area_trend = data.groupby(['Date', 'Area'])['Estimated Unemployment Rate (%)'].mean().reset_index()

plt.figure(figsize=(14, 6))
for area, color in zip(['Rural', 'Urban'], ['green', 'darkorange']):
    subset = area_trend[area_trend['Area'].str.strip() == area]
    plt.plot(subset['Date'], subset['Estimated Unemployment Rate (%)'],
             label=area, color=color, linewidth=2.5, marker='o', markersize=4)

plt.axvspan(pd.Timestamp('2020-03-01'), pd.Timestamp('2020-06-30'),
            color='red', alpha=0.15, label='Covid-19 Period')
plt.title("Rural vs Urban Unemployment Rate Over Time")
plt.xlabel("Date")
plt.ylabel("Unemployment Rate (%)")
plt.legend()
plt.tight_layout()
plt.savefig("plot4_rural_vs_urban.png", dpi=150)
plt.show()

area_avg = data.groupby('Area')['Estimated Unemployment Rate (%)'].mean()
print("\n=== RURAL vs URBAN AVERAGE ===")
print(area_avg)

# ============================================================
# 7. PLOT 5 — Monthly Seasonal Trend
# ============================================================
month_order = ['May','Jun','Jul','Aug','Sep','Oct',
               'Nov','Dec','Jan','Feb','Mar','Apr','May','Jun']

monthly_avg = data.groupby('Month_Name')['Estimated Unemployment Rate (%)'].mean()

# Use sorted unique months actually in data
actual_months = data.sort_values('Date')['Month_Name'].unique()
monthly_vals = [monthly_avg.get(m, np.nan) for m in actual_months]

plt.figure(figsize=(12, 5))
plt.plot(actual_months, monthly_vals,
         marker='o', color='purple', linewidth=2.5)
plt.fill_between(actual_months, monthly_vals, alpha=0.2, color='purple')
plt.title("Seasonal Pattern: Average Unemployment Rate by Month")
plt.xlabel("Month")
plt.ylabel("Unemployment Rate (%)")
plt.tight_layout()
plt.savefig("plot5_seasonal.png", dpi=150)
plt.show()

# ============================================================
# 8. PLOT 6 — Heatmap: Region × Month
# ============================================================
pivot = data.pivot_table(values='Estimated Unemployment Rate (%)',
                          index='Region',
                          columns='Month_Name',
                          aggfunc='mean')

plt.figure(figsize=(14, 10))
sns.heatmap(pivot, annot=True, fmt=".1f", cmap='YlOrRd',
            linewidths=0.5, linecolor='gray')
plt.title("Unemployment Rate Heatmap: Region × Month")
plt.tight_layout()
plt.savefig("plot6_heatmap.png", dpi=150)
plt.show()

# ============================================================
# 9. PLOT 7 — Labour Participation vs Unemployment
# ============================================================
plt.figure(figsize=(10, 6))
colors_area = data['Area'].str.strip().map({'Rural': 'green', 'Urban': 'orange'})
plt.scatter(data['Labour_Participation_Rate'], data['Estimated Unemployment Rate (%)'],
            c=colors_area, alpha=0.5, s=30)

# Legend
import matplotlib.patches as mpatches
plt.legend(handles=[
    mpatches.Patch(color='green', label='Rural'),
    mpatches.Patch(color='orange', label='Urban')
])
plt.title("Labour Participation Rate vs Unemployment Rate")
plt.xlabel("Labour Participation Rate (%)")
plt.ylabel("Unemployment Rate (%)")
plt.tight_layout()
plt.savefig("plot7_participation_vs_unemployment.png", dpi=150)
plt.show()

corr = data['Labour_Participation_Rate'].corr(data['Estimated Unemployment Rate (%)'])
print(f"\nCorrelation (Labour Participation vs Unemployment): {corr:.4f}")

# ============================================================
# 10. FINAL INSIGHTS SUMMARY
# ============================================================
peak = data.loc[data['Estimated Unemployment Rate (%)'].idxmax()]
lowest = data.loc[data['Estimated Unemployment Rate (%)'].idxmin()]
pre_avg = data[data['Covid_Period'].str.startswith('Pre')]['Estimated Unemployment Rate (%)'].mean()
covid_avg = data[data['Covid_Period'].str.startswith('During')]['Estimated Unemployment Rate (%)'].mean()

print("\n" + "="*60)
print("           FINAL INSIGHTS SUMMARY")
print("="*60)
print(f"Dataset period           : {data['Date'].min().date()} → {data['Date'].max().date()}")
print(f"Total records            : {len(data)}")
print(f"Overall avg unemployment : {data['Estimated Unemployment Rate (%)'].mean():.2f}%")
print(f"Peak unemployment        : {peak['Estimated Unemployment Rate (%)']:.2f}% — "
      f"{peak['Region']} ({peak['Date'].date()})")
print(f"Lowest unemployment      : {lowest['Estimated Unemployment Rate (%)']:.2f}% — "
      f"{lowest['Region']} ({lowest['Date'].date()})")
print(f"Hardest-hit region       : {region_avg.idxmax()} ({region_avg.max():.2f}%)")
print(f"Best-performing region   : {region_avg.idxmin()} ({region_avg.min():.2f}%)")
print(f"Pre-Covid average        : {pre_avg:.2f}%")
print(f"During-Covid average     : {covid_avg:.2f}%  "
      f"(+{covid_avg - pre_avg:.2f}% spike)")
print(f"Rural avg unemployment   : {area_avg.get('Rural', 0):.2f}%")
print(f"Urban avg unemployment   : {area_avg.get('Urban', 0):.2f}%")
print(f"Participation correlation : {corr:.4f}")
print("\nPolicy Recommendations:")
print("  • Covid-19 caused a sharp unemployment spike from March 2020.")
print("  • Urban areas are more vulnerable during economic shocks.")
print("  • Regions with highest rates need urgent job creation programs.")
print("  • Low labour participation regions need skills training support.")
print("="*60)
