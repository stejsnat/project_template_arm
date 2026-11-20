# Speaking Script — Rooftop Solar Potential in Winterthur

**For three presenters · B2 English · target: 5 minutes per person / 15 minutes total**

Use this as a speaking guide, not as text to read word for word. The time marks
are rehearsal targets. Speak clearly, pause when changing slides, and practise
with a timer. The appendix on slide 12 is not part of the 15-minute talk.

## Presenter 1 — Topic, data and method

**Slides 1–5 · 00:00–05:00**

### Slide 1 — Title · 00:00–00:20

Hello everyone. We are presenting our project on rooftop solar potential in
Winterthur. We used data from the Swiss federal solar map to study roof
surfaces across the whole city. Our main question is how well we can predict
the estimated yearly solar potential for buildings that the model has not
seen before.

### Slide 2 — Roadmap · 00:20–00:40

There are three parts, with five minutes for each speaker. I will introduce
the question, the data and our method. The second speaker will explain the
main patterns in the data. The third speaker will present the models, the
results and the limits of our work.

### Slide 3 — Research question · 00:40–01:40

Our research question is: How are roof area, orientation and tilt related to
the yearly solar yield estimated by the BFE? And how well can we predict this
value for buildings that are new to the model?

It is important to explain what “yield” means here. The BFE value is an
estimate of solar potential. It is not a measurement from a real solar
installation. We are studying a modelled value, not the electricity that
people have actually produced.

We also look at two different levels. A building may have more than one roof
surface. So, our dataset has many roof records, but fewer buildings. This
difference matters when we test the model. We want to know whether it can
work for new buildings, not only for other roofs on buildings it already
knows.

### Slide 4 — Data · 01:40–03:00

We collected data for the current municipality of Winterthur. The area is
about 68 square kilometres. We used the public geo.admin.ch service and the
BFE solar-map layer. The data was retrieved on the 13th of November 2026.

To cover the whole municipality, the project divided the area into 333
square tiles. Each tile was 500 metres wide. The API returns results in
pages, so the project requested the pages and removed repeated roof IDs.
It also checked the official municipal boundary and kept roofs whose
representative point was inside it.

The final city dataset contains 55,277 roof surfaces and 20,831 buildings.
This gives us a large sample across different parts of Winterthur, rather
than data from only one neighbourhood. The data comes from an official
source, but the result still depends on the map’s estimates and data version.

### Slide 5 — Method · 03:00–05:00

After collecting the data, we checked the roof IDs and prepared the
variables. In this saved run, there are no duplicate feature IDs and no
missing building IDs in the cleaned dataset.

The model uses four inputs. These are roof area, roof tilt, and two values
that describe roof orientation. We use sine and cosine for orientation
because angles wrap around. For example, an angle near 180 degrees is close
to an angle near minus 180 degrees. A normal number line would make these
two directions look far apart, but the sine and cosine values represent
their circular relationship better.

We also use the logarithm of roof area. This helps the model deal with the
wide range between very small and very large roofs.

We left out fields that are already based on the estimated solar yield.
Including them could give the model information that would not be available
in a fair prediction. This problem is called data leakage.

Finally, we saved the cleaned data in a CSV file and a local SQLite database.
The project also supports PostgreSQL, but that extra option should only be
claimed if a real PostgreSQL connection was used. The next speaker will show
what we learned from the prepared data.

---

## Presenter 2 — Data patterns and statistics

**Slides 6–8 · 05:00–10:00**

### Slide 6 — Exploratory analysis · 05:00–07:10

I will now explain the main patterns in the data. This chart compares the
number of roof surfaces in each BFE suitability class with the median
estimated yearly yield for that class.

Class 3 has the largest number of roofs, with about 18,156. Class 5 has far
fewer roofs, with 553. However, the median estimated yield is highest in
class 5, at about 19,894 kilowatt-hours per year. This shows why we should
look at both the number of roofs and the estimated yield. The most common
class is not the class with the highest median value.

Across all roofs, the average roof area is about 93 square metres. The
median estimated yield is about 7,991 kilowatt-hours per year, while the
average is about 16,072. The average is much higher than the median. This is
because the distribution is right-skewed. Most roofs have lower estimated
values, but a small number of very large roofs have much higher values and
pull the average upwards.

These are summary statistics for BFE estimates. They should not be read as
the amount of electricity that every roof will actually produce.

The class chart also reminds us that a class label is only one part of the
picture. Roof size varies within each class, and the estimated yield varies
too. We should not use the class number alone to make a decision about a
specific roof. The detailed roof values and the map are useful for exploring
individual cases.

### Slide 7 — Spatial view · 07:10–08:30

This slide shows the roof outlines across Winterthur. The project keeps the
roof shapes from the API and changes their coordinates from the Swiss
coordinate system to WGS84. This makes them suitable for the interactive
map.

The map in the project lets a user explore individual roofs. It shows the
suitability class, roof area and estimated yearly yield. This is useful
because a table alone does not show where the roof surfaces are located.
The map helps us see the spatial data and explore areas across the
municipality.

The image on this slide is a sample of the saved roof shapes. It is not a
street map, and it does not prove that one area will produce more real
electricity than another. It is a visual way to understand the coverage and
geometry in our dataset.

In the interactive version, viewers can select a roof and see its stored
information. This links the map to the data table: each shape represents a
record that was included in the analysis. It is an example of how geographic
data can make a large dataset easier to explore.

### Slide 8 — Statistical relationship · 08:30–10:00

We tested the relationship between roof area and the estimated BFE yield
with Spearman’s rank correlation. The result is 0.977, with a p-value below
0.001. A value close to 1 means that larger roofs generally have higher
estimated yields in this dataset.

The p-value tells us that a relationship this strong would be very unlikely
if there were no relationship in the data. It does not tell us that roof
area causes the full change in yield. Other roof features also matter, and
the target itself is an estimate.

The scatter plot shows 3,500 roofs from the full dataset. Both axes use a
logarithmic scale, so we can see small and very large roofs on the same
chart. The statistical test uses all 55,277 roofs.

So, the main message is a strong association between area and estimated
yield, but not proof of cause or real production. The next speaker will
explain how we tested predictions on separate buildings.

---

## Presenter 3 — Models, results and conclusion

**Slides 9–11 · 10:00–15:00**

### Slide 9 — Model design · 10:00–11:30

For model testing, we separated the data by building. This is important
because one building can have several roof surfaces. If roofs from the same
building were in both the training and test data, the model could have an
unfair advantage.

The training set has 44,222 roofs from 16,664 buildings. The test set has
11,055 roofs from 4,167 buildings. There is no building overlap between the
two sets. So, the test asks how well the models predict roofs from buildings
that they did not see during training.

We compared multiple linear regression, Random Forest and a simple
median baseline. The models use roof area, orientation and tilt. We removed
fields that directly contain or closely describe the target, to reduce
data leakage.

### Slide 10 — Results · 11:30–13:30

The Random Forest performed best on the building test set. Its R-squared is
0.992. In simple words, this means it explains 99.2 percent of the
variation in the BFE target values in this test. Its RMSE is about 2,887
kilowatt-hours per year, and its MAE is about 989 kilowatt-hours per year.

The linear regression also performs better than the baseline, but its
errors are larger. Its R-squared is 0.821, its RMSE is about 13,857, and
its MAE is about 2,282 kilowatt-hours per year.

Linear regression looks for a simpler, steady relationship between the
inputs and the target. A Random Forest can represent more complex patterns
between features. In this dataset, that extra flexibility seems helpful.
However, a strong test score does not mean that every individual prediction
is exact.

The median baseline performs worst. Its R-squared is negative 0.049, its
RMSE is about 33,557, and its MAE is about 12,022 kilowatt-hours per year.
The Random Forest reduces RMSE by about 91.4 percent compared with this
baseline.

RMSE gives more weight to large mistakes. MAE is the average size of the
absolute prediction error. These numbers are in kilowatt-hours per year,
and they compare predictions with BFE estimates, not with meter readings.

The feature-importance chart shows that roof area has the largest share in
the Random Forest, at 97.7 percent. This tells us how the model uses its
inputs. It does not prove that roof area alone causes the yield.

### Slide 11 — Conclusion and limits · 13:30–15:00

To answer our question: roof area has a very strong relationship with the
BFE estimated yield, and the Random Forest predicts these estimates well
for buildings it did not see during training.

But there are limits. First, the target is solar potential from a model,
not measured electricity from real installations. Second, our analysis
covers Winterthur and one saved data run. The API data can change, and the
results may be different in another city. We would need fresh data and
testing in other regions before making broader claims.

Our main conclusion is that roof features can help predict BFE potential
for new buildings in this city. This is useful for understanding the
dataset, but it is not a guarantee of real energy production.

Thank you for listening. We are happy to answer your questions.

---

## Quick pronunciation and rehearsal notes

- **BFE:** say the letters “B-F-E”.
- **kWh:** say “kilowatt-hours”.
- **R-squared:** say “R squared”.
- **Spearman:** say “SPEER-man”.
- Practise once with a timer. If a section is short, explain the chart in
  your own words. Do not speak faster just to finish the script.
- Use the appendix only if the teacher asks for supporting evidence.
