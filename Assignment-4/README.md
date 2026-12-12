# CS 424 - Fall 2026 Group Project: Analysis on UIC Student's Commute

**Group Members:** Masa Milojkovic, Sara Alaidroos, Shuroq Hussein

# Assignment 4: Findings

## Task 1: Build your Final Visual Analytics Interface

### Overview

Our interface is two linked pages, `dashboard.html` and `kmeans_dashboard`, and can be flipped between with a tab filter at the top of our interface built with Altair (Vega-Lite) and a small HTML/JavaScript wrapper. It addresses one question: **what shapes a commute to campus?** The three factors we examine are *where* people start (origin), *how* they travel (mode), and *conditions* (weather and day of the week). Every view responds to the same shared selections, so the page works as one analysis tool rather than separate charts.

<img width="1763" height="985" alt="image" src="https://github.com/user-attachments/assets/6e1a9fa9-032a-4040-84c5-5d1e7ca2e448" />

### Views

| View | What it shows | Question it supports |
|---|---|---|
| **Origin map** | One circle per origin town or neighborhood. Size is trip count and color is average commute time. A diamond marks the destination (UIC). | Where do long commutes come from? |
| **Distance vs. duration scatterplot** | Every trip, colored by transport mode. | How does commute time grow with distance, and how does that differ by mode? |
| **Average commute by day and mode** | Grouped bars for Monday to Friday, split by mode. | Is a given day worse, and is that driven by one mode? |
| **Mode summary** | Mean commute time and ±1 SD per mode, with trip counts in tooltips. | Which mode is faster, and which is more consistent, for the current selection? |

Each view answers a different question: the map is spatial, the scatterplot relates distance to time, the bars show variation across days, and the summary compares modes statistically. None of them repeats another.

### Coordinated interaction

All views share one selection state:

| Control | Views it updates |
|---|---|
| **Weather dropdown** | All views |
| **Day dropdown** | Map, scatterplot, and mode summary filter to that day. The day bars dim the other days rather than removing them, so they can still be compared. |
| **Click an origin on the map** (shift-click for several) | Scatterplot, day bars, and mode summary |
| **Drag a distance range on the scatterplot** | Day bars and mode summary |
| **Click a mode in the legend** | Map, scatterplot, day bars, and mode summary |

For example, a viewer can select rainy days, click the suburban origins on the map, and brush trips of 20-40 miles. The day bars and the mode summary then show how rainy-day commutes from those origins compare across modes. No single chart could answer that question alone.

### Analytical interactions

- **Filtering:** weather, day, and mode.
- **Selection:** clicking one or several origins on the map.
- **Brushing:** dragging over a distance range, with the mode summary recomputing the mean, spread, and trip count for the brushed trips 
- **Comparison:** the day bars and mode summary compare modes side by side under the current filters.
- **Details on demand:** tooltips on map circles, scatterplot points, bars, and summary bars show exact values and trip counts.

### New functionality beyond Assignment 3

Assignment 3 had a scatterplot with a brush-linked mode summary. The new additions are:

1. **Origin map.** We hand-built a lookup table of approximate town and neighborhood center coordinates (`data/lookups/location_coords.csv`) and plotted trips on a county basemap. Selecting origins on the map filters every other view, which links geography to commute time, mode, and day.
2. **Day-of-week bars by mode**, linked to the map, brush, and filters.
3. **Shared global filters** (weather and day) that apply across all views.
4. **Integrated layout:** one page with a filter bar on top, replacing separate files.
5. **[K-means clustering, extra credit]:** described in the extra credit section.

### Evaluation-driven refinements

Our Assignment 3 study compared a static and an interactive scatterplot on two tasks: comparing average commute time (Task 1) and comparing consistency (Task 2) for Car vs. Train. After a pilot (P01-P02), 10 participants (P03-P12) answered 40 questions. Interactive accuracy was 95% vs. 85% for static, and mean time was 14.9 s vs. 16.0 s. Task 1 was answered correctly every time. All four errors were Task 2, Variant B (30-40 miles).

#### Refinement 1: Linking the legend across every view

- **Observation:** Most participants did not use the legend to isolate a mode, and the interactive version did not speed up Task 2 (15.4 s vs. 13.7 s static). In Assignment 3, the legend only affected the scatterplot and the mode summary, so there was little reason to use it. We concluded that the interactive version needed to encourage more engagement with the legend and the linked views.
- **Change:** In the final interface, clicking a mode in the legend filters the origin map, scatterplot, day bars, and mode summary at once. A viewer can ask "where do Train trips come from?" or "is Monday worse for Car only?" with one click.

- **Before:** Assignment 3 screenshot with a mode selected (two views react) 
<img width="1295" height="565" alt="image" src="https://github.com/user-attachments/assets/8e9f3c8d-ac0d-4948-a799-042795d9f739" />

- **After:** final dashboard with the same mode selected (all four views react)
  <img width="1285" height="966" alt="image" src="https://github.com/user-attachments/assets/37d6f572-b2df-46eb-9757-892f0cbacc37" />

#### Refinement 2: Keeping brushing and the linked summary as the core interaction

- **Observation:** Interactive accuracy was higher than static (95% vs. 85%), and the interactive version was faster on Task 1 (14.5 s vs. 18.4 s). The only task where brushing did not help speed was Task 2 (consistency), so the evidence supported keeping it.
- **Decision:** We kept the brush-linked mode summary (mean, ±1 SD, trip count) as the central comparison tool and connected it to the new views. Brushing a distance range now also updates the day bars, so a viewer can check whether a pattern at similar distances holds across days.

- **Before:** Assignment 3 brush with linked summary
<img width="1352" height="586" alt="image" src="https://github.com/user-attachments/assets/c7e78fea-ecc5-48a7-ad93-1c4a46f22a67" />

- **After:** final dashboard with the same brush also updating the day bars
<img width="1232" height="853" alt="image" src="https://github.com/user-attachments/assets/6ef92bfe-dc4a-4343-99cc-733566114ea6" />

## Implementation notes

- Built with Python (pandas, Altair). `source-code/dashboard.py` reads `data/processed/commutes_clean.csv` and the coordinate lookup, then writes `dashboard.html`.
- Run with `python source-code/dashboard.py`, then open `dashboard.html`. An internet connection is needed for the basemap and script libraries.
- Origin coordinates are approximate town or neighborhood centers, not exact addresses. Responses whose origin was "Chicago (unspecified)", "Suburb (unspecified)", or "Other" have no map position, but they still appear in all other views.
- Weather and day dropdowns are HTML controls that set the same parameters the charts read, which lets the filter bar sit above the charts.

## Task 2: Investigate Your Data and Report Findings

### Analytical question 1

Does picking a car or a train as a transportation mode change how long the commute takes for the people traveling the same distance?

This relates to our first domain question: What is the biggest indicator that there will be a longer commute time in someone’s day?

### Analytical process

I investigated the scatter plot and selected Transport Mode to be Car and Train. I then highlighted different distance ranges (10-20, 21-30,31-40) and then I looked at the lower 2 graphs and recorded data (Average commute by day and mode graph and Selected trips: average and spread by mode).

### Finding 1

On average, the same commute distance will on average take longer by train than by car.

### Supporting evidence

| Range    | Average time Car         | Average time Train
| -------- | -----------------------  | -----------
| 10–20 mi | 45.9 (n = 33)            | 64.8 (n=37)
| 21–30 mi | 57.7 (n = 31)            | 64.3 (n = 20)
| 31–40 mi | 68.6 (n = 12)            | 80.6 (n = 21)

#### Notes for the process:

* For the distance 10-20 miles, Graph 3 shows that Train has a greater average time in minutes for every single day of the week than car. I checked the total number of car and train data for each day to see if there is a day where one is much higher than the other, but everyday had almost the same number of car and train commutes so that had a minimal impact on the average commute in minutes. “Selected trips: average and spread by mode” shows the average across all days of the week, and that is shown in the table above. We can clearly see that for the distance range 10-20 miles, the train has the longer average commute time 45.9 mins vs 64.8 mins.
  
<img width="461" height="383" alt="1" src="https://github.com/user-attachments/assets/60f81e65-7034-42fe-a50c-99fb1f8e8bfa" />

* For distance ~21 - 30 miles, ‘Average commute by day and mode’ shows that Train on average takes longer than Car on any day of the week. I checked again for the number of cars and trains for each day and they were again very similar, the only day I noticed a bigger difference was Wednesday where we had 8 car commutes and 4 train commutes, however the trains still took longer. ‘Selected trips: average and spread by mode’ graph shows that Train on average takes 64.3 minutes while Car takes 57.7 minutes for this distance range.
<img width="462" height="391" alt="2" src="https://github.com/user-attachments/assets/ef32c15a-e0ce-4c88-935f-4458cfbb10ee" />

* For distances 31-40 miles, the same trend is present: Train commute takes longer on average for every single day of the week. The commute time from ‘Selected trips: average and spread by mode’ shows that Train on average needs 80.6 minutes and Car needs 68.6 minutes to travel the same distance. This is consistent with previous two distances inspected which is a strong reason to conclude our finding.
<img width="459" height="383" alt="3" src="https://github.com/user-attachments/assets/1fb42f13-09c5-416c-ad4f-7fb5d9d66d3b" />

* One thing to notice is that for  the greatest range distance inspected (31 - 40), the train is the more popular transportation type. This also answers one of our questions we had throughout the assignment on how the distance from UIC changes the transportation mode choice.

### Interpretation and limitations

All checks for different distance ranges show us the same pattern, which made us conclude that the distance alone is not the strongest predictor of length of commute but the mode of transportation as well. Specifically, people that use trains on average have a greater commute time. Some limitations where uncertainty might arise is the fact that respondents most likely estimated their commute time and rounded it up or down, this wouldn’t change our results by too much but one way to address is would be to make it clear on the form that it’s important to have the exact time of commute and not the estimate.

### Analytical question 2: 
Does distance predict the mode someone might use to commute on campus?
This relates to our second domain question: Does distance predict transportation mode choice? 

### Analytical process: 
The process followed the same idea and number as in our previous finding. This time, instead of the distance, we were looking at the number of people who use the same transportation type. In the scatter plot, we decided to inspect more distance ranges (0-10, 11-20, 21-30, 31-40, 41-50) but this time for all transportation modes. We recorded the number of people that used a specific transportation type by looking at the ‘Selected trips average and spread by mode’ and hovering over every mode to see the total number. We wrote everything in the table, from which we drew our conclusions for the finding. Here is an example picture of how we interacted with the interface. 

<img width="935" height="780" alt="finding2" src="https://github.com/user-attachments/assets/64adbf62-31e9-4bbb-bb24-5e9ed13a2f92" />


### Finding 2:
Distance predicts the transportation mode choice. People living close to campus are more likely to choose walking, but as distance increases, so does the number of people who only use the car and train for transportation.

### Supporting Evidence

| Range    | Car    | Train  | Bus    | Walk  | Bike
| -------- | ----   | ------ |-----   |-----  | ------
| 0-10 mi  | n= 17  | n = 5  | n = 16 | n = 32| n = 5 
| 11–20 mi | n = 32 | n = 34 | n = 0  | n = 0 | n = 0
| 21–30 mi | n = 31 | n = 20 | n = 0  | n = 0 | n = 0
| 31–40 mi | n = 12 | n = 21 | n = 0  | n = 0 | n = 0
| 41-50 mi | n = 0  | n = 13 | n = 0  | n = 0 | n = 0  


Notes: 
* The table shows the total number of trips with the specific mode for the specific distance range. Some of the results we saw were something we expected, specifically for the closest and furthest distances (0-10 and 41-50), while we were surprised by the results for the middle distance range. 
The 0-10 miles range shows the greatest variety of transportation modes being used, which is what we expected. The most popular mode is walking, and the least popular are bike and train
* People who live in an 11- 20-mile range use only cars or trains as their transportation mode, which is not something that is expected. We thought there were going to be many more bus riders. The numbers of trains and cars are pretty similar for this distance range: 32 vs 34
* We can see the change in the number of trains and cars for the distances 21-30 and 31-40. The car is a more popular option for the distance 21-30 miles (31 cars vs 20 trains), which was not that surprising for us because, from our previous finding, the commute by car on average takes less time for this distance range and mileage is not too high, so people probably believe that it still pays off in terms of gas. For the distance 31-40 miles, we can see that the train becomes a more popular option (12 cars and 21 trains), and even though we found out that at this distance commuting takes less time by car, it makes sense that people would prefer trains for miles this big.
* People commuting 41-50 miles only use trains as their transportation mode (0 cars vs 13 trains)

### Interpretation and limitations:
The result suggests that distance has a great impact on the transportation mode someone might choose. We paid close attention to the middle-range distance because those are the ones where people don’t have a lot of choice in which mode to pick (people who live close to campus can walk, bike, or drive, while people living further away realistically only have cars and trains as options). One limitation for further distance ranges is that we don’t know whether people traveling the same distance but in different neighborhoods have different access to train stations or don’t have train lines to UIC at all, which might limit their ability to pick trains as an option. If we were to continue with this assignment, we would like to investigate the impact of lack of trains on our results and find in more detail which neighborhoods are impacted by this.

### Analytical question 3: 
Is there a specific day of the week when a car commute takes longer compared to the rest of the week?

This connects to our last domain question: Is there a day when the commute takes longer compared to the rest of the week?

### Analytical process:
We selected the Transport mode to be the car in the scatter plot. We then looked at an “Average commute by day and mode” graph and recorded the average number of minutes per trip for each day, Mon-Fri, and the number of trips. Once we recorded our values into the table, we went back to the scatter plot and selected the distance ranges that we previously saw had the greatest number of car commutes: 11-20 miles(n=32) and 21-30(n=31). We repeated the same process for both ranges. For each day, we wrote the average number of minutes and number of commutes. We wanted to compare these specific ranges with the first column of all mile ranges to see if the day with the largest average minutes of commute would stay the same or change, and based on that, we stated our finding. Example picture:

<img width="464" height="386" alt="finding 3" src="https://github.com/user-attachments/assets/ce500a15-31c2-4837-8025-d0659e356e59" />

### Finding 3: 
Our analysis suggested that there is no specific day of the week where car commute consistently takes longer than for the other days. Checking different mile ranges showed us that the day with the longest average commute keeps changing.

### Supporting evidence

<img width="482" height="394" alt="finding 3-2" src="https://github.com/user-attachments/assets/ae2561d9-d422-470c-8b98-add135437e3d" />

<img width="452" height="391" alt="finding 3-3" src="https://github.com/user-attachments/assets/7957562f-80e3-488c-b0e5-bb48bd61a378" />



| Day of the week| Car trips avg time(mins)| Car trips avg time(mins) 11-20 miles| Car trips avg time(mins) 21-30 miles|
| ---------------| ----------------------- | ------------------------------------|-------------------------------------   
| Monday         | 49.3 (n = 24)           | 46.3(n = 7)                         | 55 (n = 6) |
| Tuesday        | 51(n = 20)              |44.8(n = 9)                          | 63.9(n = 7)  
| Wednesday      | 52.2(n = 17)            | 51.3(n = 4)                         | 54(n = 8)  
| Thursday       | 54.8(n = 16)            | 48.4(n = 7)                         | 59.7(n = 6) 
| Friday         | 49.1(n = 15)            | 39.4(n = 5)                         | 55.3(n = 4)


#### Notes for the process:
* The second column shows the average total minutes of commute for each day Mon-Fri. Looking only at this column, we could conclude that Thursday takes the longest, 54.8 mins. In order to check this, we were looking at specific mile ranges, 11-20 miles as well as 21-30 miles, to make sure that the trips we are looking at travel similar distances and be more accurate.
* Friday seems to have the smallest average commute time: 49.1 mins. The difference between the average time on Thursday and Friday is only 5.7 mins
* Looking at the third column for a range of 11-20 miles, we can see that now Wednesday is the day with the highest average commute time(51.3 mins), which is different from what we expected.
* Similarly, for the range 21-30, we can see that now Tuesday is the day with the highest average commute time(63.9 mins), which differs from the previous 2 calculations
* We were confident that there isn’t one specific day of the week when average commute time is significantly longer than for the rest, since for all our calculations it didn't show one consistent day.

### Interpretation and limitations
Our results suggest that the day of the week doesn’t have a strong impact on someone’s commute time. One limitation is that we ended up with very few data points per day once we split the data by mile ranges, which might have an impact on the final result for that day in case there was an outlier. Additionally, we chose cars as a transportation mode because we thought that this would show the greater difference throughout the week, whereas train commutes would probably be more consistent. We haven’t looked at other transportation modes because we wanted to focus on car commutes for this analytical question, so it’s important to consider that this conclusion might be different for walking or biking, for example.


### One Question our data could not adequately resolve

Does weather affect transportation modes for people who walk or bike to UIC?

This was one of our original domain questions, however, after looking at the respondents' data, we concluded that we can’t resolve this. The bike has only a few data points, and a new form that we created throughout the project is collecting one day per submission, which made it impossible for us to track whether the same person is going to change their transportation mode depending on the weather.

## Task 3: Document the Evolution of Your Project

### Questions and Data 

Our original domain questions from `Assignment #1` were very broad. We came up with the following four initial questions:

* What is the biggest indicator that there will be longer commute times in someone’s day?
* Does neighborhood/distance predict transportation mode choice?
* Does weather affect transportation modes unequally?
* Is there a “worse day to commute”?

Originally, our data limited what we could ask. The original data consisted of distance and commute time across 15 minute ranges, starting location was free text, and entries were collected on a weekly basis, causing a lot of our data to become aggregated or unstandardized.

The original domain questions were also too narrow in regards to what the data could support. We thought that question 3 and 4 were difficult to support given the data we collected. So we decided to revisit to the following:

* Does weather affect transportation modes for people who walk or bike to UIC?
* Is there a day when the commute takes longer compared to the rest of the week?

The `Assignment #2` guiding questions, such as which mode the majority uses and which time windows have the most commuters, acted as a checkpoint for which questions the data could effectively support.

Our data collection also revealed limitations because of the format of the dataset and variable types. Examples included the need to clean the data because of entries where students submitted 12:30 AM rather than PM. Or where mileage didn’t line up with the starting location, so we utilized commutes coming from nearby or the same cities in order to gain a more accurate mileage. Our sample data also skews towards more students we know, generally in engineering and computer science. These limitations have an effect on how far any finding can be generalized.

The question that drove our final analysis changed the most. `Assignment 4` asks whether the choice between car and train changes how long a same-distance commute takes. That question came from `Assignment 1`’s question one and two combined, and it only became supported by our data after the form change. Overall, the idea that we are trying to support with these questions is “What shapes a commute to campus?”

### Visualization Design

Our original sketches in `Assignment 1` covered five overall different designs:

* Daily count bar charts
* Line charts of departure times based on weather, mode of transportation, or day
* Stacked bar charts of distance by mode
* Per-respondent line charts by day
* Weather and commute type heat maps

<img src="../Assignment-1/Task5Sketch4.png" alt="Assignment 1 Task 5 Sketch" height="400" /> 
<img src="../Assignment-1/Task5Sketch5.png" alt="Assignment 1 Task 5 Sketch" height="400" /> 
<img src="../Assignment-1/Task5Sketch6.png" alt="Assignment 1 Task 5 Sketch" height="400" /> 

We noticed during the sketch and ideation phase, that most of these sketches assumed precision that we did not have, and the heatmaps relied on eyeballed shading.

`Assignment 2` is where we decided to rebuild the ideas we originally had with real data. We originally used a plotly line chart of commute time by mode using 5-minute windows. Our bike and carpool data was shown as dots because they had too few trips for a  curve. Then we went back and made a couple changes because we felt like it didn’t accurately represent our dataset. The Vega-Lite version paired a weather-by-duration heatmap with a distance-by-duration scatterplot colored by mode. At first we thought to use a weather dropdown list to filter the charts, but we removed it because filtering collapsed the heatmap to one column and destroyed the comparison it was meant to show. Instead we had it set so that clicking a heatmap cell to highlight trips in the scatterplot replaced it.

<img src="../figures/Assignment-2/task5_plotly_static.png" alt="Assignment 2 Visualization" height="400" />
<img src="../figures/Assignment-2/task5_vega_static.png" alt="Assignment 2 Visualization" height="400" />

`Assignment 3` is where we turned the scatterplot into the main focus of the user study. We made a static and interactive version with three features:

* Dragging a distance range to update a linked bar chart and isolate the spread selected
* Clicking modes in the legend to isolate based on transportation mode
* Hovering over specific marks on the scatterplot to reveal specific trip details in a pop up.

<img src="../figures/Assignment-3/scatterplotStatic.png" alt="Assignment 3 Visualization" height="400" />
<img src="../figures/Assignment-3/interactiveScreenshot.png" alt="Assignment 3 Visualization" height="400" />
<img src="../figures/Assignment-3/filteringinteractivevisualizaiton.png" alt="Assignment 3 Visualization" height="400" />

In `Assignment 4`, we moved from separate visualization charts, to a coordinated dashboard. We also split it into two pages. One page is based on just the original data and transportation modes, the second page was an implementation of K-Means Clustering, and organizes our data points into k-amount of clusters based on the selection of the user, and displays and allows you to interact with the data based on clusters. The commute-mode page keeps the origin map and the shift-click select that we implemented. We also plotted the cities onto a map of Illinois to grant the user more information about where specific cities are located. In this final dashboard, we revisited a couple of designs and ideas we generated in earlier Assignments, but with our new data: 

* **Overplotting:** `Assignment 2` suggested transparency or jitter. The `Assignment 4` scatterplot uses opacity and the trip map offsets each origin’s dot by a seeded random nudge in order to ensure that all data points were seen by the user. 
* **Legend behavior:** `Assignment 3` found that isolating a mode made the other modes disappear from the summary. Our `Assignment 3` report proposed fading the unselected modes instead, and now our `Assignment 3` visualizations do so. 
* **Composition:** `Assignment 1` had a stacked bar of mode by distance. The 100% stacked bars we first tried to implement into our dashboard for cluster comparisons were hard to read, so we replaced them with shared heatmaps so the user can see what defines different clusters. 
* A dropdown menu was revisited for weather and day isolation, but it filters the charts without removing comparisons. That is the opposite of the lesson from `Assignment 2` and is worth nothing since this is where we reversed an earlier decision made in order to effectively support domain questions.

Below are some static screenshots of the dashboard, as well as the extra credit portion we implemented with k-means clustering. You can launch them directly by opening `dashboard.html` or `kmeans_dashboard.html` in browser. Both are linked together through html tabs. So only one needs to be launched to access both.

<img src="figures/dash.png" alt="Assignment 4 Dashboard" height="500" />
<img src="figures/kmeans.png" alt="Assignment 4 Kmeans" height="500" />

### Evaluation and What it Changed:

Our `Assignment 3` study had 10 main participants after a 2 -participant pilot, we tested two hypotheses:

* Brushing will improve accuracy and speed on comparison questions 
* Interactive visualizations will help people compare modes at similar distances. 

The pilot changed the way the study was framed, both pilot participants were confused about what the question “more consistent commute times” meant. So we reframed the question to define consistency as the smaller standard deviation and used the new reframed question for all main sessions. Pilot participants were also confused about what the term “brushing” meant in our instructions and didn’t know how to utilize the interactivity of the visualization. So in our main run, we decided to explain how to utilize the brushing tool and showed them an example of how to interact. 

Task 1 (comparing average commute time) was correctly answered by all participants. Task 2 (comparing spread) had 4 responses that were wrong, and these came from Variant B of the question which covered the 30-40 mile range. The answer was the Car was a more consistent mode of transportation, but every participant answered the Train. 

The speed hypothesis did not hold. Mean completion time was 16.0 seconds for static and 14.9 seconds for interactive. Interactive was faster only for Task 1, and it was slightly slower for Task 2. Several participants said they assumed the answers were Train, and some did not interact with the brush. We recorded this as a limitation and a sign that the procedure should tell participants not to assume a pattern from earlier answers.

Those results shaped `Assignment 4` in three ways. We now use a fading design instead of hiding unselected groups. We added the K-means page so that viewers can compare groups defined by the data instead of by mode alone. And we treated the conclusions as tentative, because a 10-person study cannot establish a difference that small.

### Findings

`Assignment 4` produced a finding we did not expect. Our `Assignment 1` assumption was that distance would be the main predictor of commute time, with mode following from distance. The brushed comparison showed that at the same distance, the train takes longer on average than the car. The gap appears at each range we checked: 45.9 minutes by car against 64.8 by train at 10 to 20 miles, 57.7 against 64.3 at 21 to 30 miles, and 68.6 against 80.6 at 31 to 40 miles. The same ordering was held on each weekday we checked, so day-of-week does not explain it.

That result changes the question we are asking. Our original question was which single attribute predicts a longer commute. The finding suggests mode matters on its own, not only as a route to distance. It also raises a new question we cannot yet answer: whether the train's longer times reflect the trains themselves or the longer walks and transfers that come with them, which our data does not record.

The data also showed patterns we had not expected. Car commute times were far more spread out than train times at the same distance, which the scatterplot made visible. Bike and Carpool have too few trips to say anything, and our `Assignment 2` findings about Bike, where all trips fell in one time window, still stand.

### Overall how our approaches evolved

Our approach moved from broad questions to a specific one, and from single charts to a coordinated dashboard. `Assignment 1` started with four broad domain questions and sketches that assumed more precision than our data had. The form change in `Assignment 2` forced us to narrow those questions to what the data could support and rebuild the visualizations with real values, which took us from a Plotly line chart to a linked heatmap and scatterplot. `Assignment 3` turned that scatterplot into the focus of a user study, and its results pushed us toward fading unselected groups instead of hiding them. `Assignment 4` brought these lessons together in a dashboard split across two pages, and it surfaced a finding we did not expect: at the same distance, trains take longer than cars. Across the project, the main shift was from asking which single attribute predicts a longer commute to asking how distance and mode work together. Each change came from a limitation we found in either the data or our evaluation.

## Task 4: Development Process and Individual Contributions

### Substantive Technical Challenge #1

**Precomputing K-Means vs Computing it Live**

The K-means page lets the user change k from 2 to 8, and every chart should update. Early on, the page lagged when the slider moved, and some charts did not settle on the new value. We first assumed the cause was latency. Testing showed two separate problems: a real delay in updates, and formatting errors such as overlapping labels and numbers landing in the wrong cell.

This was hard becasue Vega-Lite runs in the browser and cannot run scikit-learn. A live design would need either a server that reruns KMeans on every change or a JavaScript clustering implementation. In addition, an error in one Vega transform appeared to stop the whole update pass, so some charts kept old values while the rest of the page looked responsive. This made the lag and the stale values hard to tell apart.

Approaches Considered:

- Live clustering in the browser with JavaScript k-means or Pyodide. We rejected this because it adds a heavy dependency, and the results could differ from the Python run used for the rest of the analysis.
- A Python server that reruns KMeans on each request. We rejected this because the assignment calls for a static HTML deliverable.
- Precomputing a clustering for every k from 2 to 8 in pandas, with one column per k (`cluster_k2` through `cluster_k8`). The slider only chooses which column each chart reads.
- A full data cube across k, weather, day, and distance bins. We considered it because the group had discussed data cubes, but it multiplies the rows every chart carries, and the only control that needed to be instant was k.

We decided to utilize option 3 and extended it. `build_cluster_summary` and `build_share_table` precompute per-cluster statistics and category shares for each k, so the summary and heatmaps read small tables. with_cluster computes the active cluster from the slider inside Vega, so the trip map and scatterplot update without new data. For the formatting problems, we set `sort="ascending"` on the cluster axes, because `sort=None` used the order of rows in the data, which changed with k and reshuffled the columns. We also precomputed the low and high bounds for the error bars, which removed a calculated transform that was failing during updates.

<img src="figures/kmeanscode.png" alt="Code Snippet of K Means Precomputations" height="500" />
<img src="figures/kmeanscode2.png" alt="Code Snippet of K Means Precomputations" height="500" />

Limitations include the following:

- The slider only covers k from 2 to 8. Changing the clustering features or the range requires rerunning the script.
- The heatmaps and the cluster summary read precomputed tables for all trips at each k, so they do not respond to the weather or day dropdowns or to the distance brush. The scatterplot and day bars still do.
- The HTML file carries every precomputed table, so it grows as the grid of k values or filters grows.

Learnings:

- Measure before optimizing. We first treated the problem as latency, but most of what we saw was formatting and stale rendering.
- Precomputing turns a computation problem into a lookup problem, but it also fixes which questions the page can answer. Any filter that has to stay live must either be built into the tables or handled by Vega.
- When one view looks stuck, check the browser console before changing the data. A single failing transform can leave some charts updated and others stale.

### Substantive Technical Challenge #2

**Coordinating one set of filters across four linked views**

Our final dashboard has five controls (weather, day, map selection, distance brush, legend) that must update four charts (origin map, scatterplot, day-of-week bars, mode summary). Making them behave as one system, and not as four separate charts, took several attempts.

The technical problem: The first version of the weather filter was a dropdown bound to a point selection with an "All" option. Choosing "All" grayed out every point in the scatterplot. The cause was that "All" is not a value in the `weather` column. A point selection only matches rows whose `weather` equals the selected value, so "All" matched nothing. Once that was fixed, a larger problem remained: each control had to affect some views and not others, and the views had to stay consistent with each other.

Why it was challenging:

- Vega-Lite lets a selection or parameter be defined on one chart and read by others only through filter expressions, so every chart needs its own chain of `transform_filter` calls, and a mistake in one chain affects that chart alone and fails silently.
- The controls have different meanings. Weather should remove rows from every chart. Day should filter the map, scatterplot, and summary, but the day bars need to keep all five days visible so they can be compared. The legend should affect all four views, and the brush should affect only the two charts that summarize the brushed trips.
- Each chart has its own color scale. Without extra settings, Vega-Lite tried to merge them into one shared scale and legend.

Approaches considered:
1. A point selection bound to a dropdown with `init` set to "All". This is the version that grayed out everything, because "All" is not in the data.
2. Adding an "All" row or value to the dataset. We rejected this because it would pollute the data and double-count trips in the aggregates.
3. A weather dropdown that filtered both charts of the Assignment 2 heatmap and scatterplot. It worked technically, but filtering collapsed the heatmap to a single column and removed the comparison the chart was built to show, so we redesigned it around click selection.
4. Plain parameters with explicit filter expressions that handle "All" themselves, shared by all four charts. This is what we kept.

Resolution: The first version of the weather dropdown grayed out every point when "All" was chosen. We replaced the selections with two plain parameters and wrote the "All" case into the expression itself:

<img width="757" height="67" alt="image" src="https://github.com/user-attachments/assets/e7945378-cfc2-4fc0-afcf-1d9c90e873f8" />

Each chart then applies exactly the subset of filters that fits its question:

| View | Filters applied | How it differs |
|---|---|---|
| Origin map | weather, day, legend | The map defines the origin selection, so it does not filter itself. |
| Scatterplot | weather, day, map origins | The brush and legend fade points instead of removing them. |
| Day bars | weather, map origins, brush, legend | Day uses `DAY_OK` as an opacity condition, so other days dim but stay visible. |
| Mode summary | weather, day, map origins, brush, legend | Recomputes mean, SD, and trip count for the remaining trips. |

For example, the day bars chain is:

<img width="982" height="192" alt="image" src="https://github.com/user-attachments/assets/753619f7-820e-4ea1-92e7-010df993c182" />

We set `resolve_scale(color="independent", size="independent")` on the concatenated charts so each view keeps its own legend. Selections are attached once, to the scatterplot via `add_params`, and the other charts read them through their filter chains.

Final dashboard with locations set to Algonquin and Hanover Park, Day set to Wednesday and a distance range brushed on the scatterplot. The scatterplot fades trips outside the brush, the day bars dim the other days, and the mode summary recomputes for the selected trips:

<img width="1237" height="957" alt="image" src="https://github.com/user-attachments/assets/93acaeba-9ae8-4a31-bfa5-5fb899bb4d3d" />

Remaining limitations:
- Filters apply to the commute-mode views only. The K-means heatmaps read precomputed tables, so they do not respond to the weather and day dropdowns or the brush. (Shuroq's Challenge #1 describes this.)
- With about 250 responses, many combinations of weather, day, mode, and origin leave 1 or 2 trips in a bar. Tooltips show the trip counts, and we report findings as "in our sample".
- Because every chart applies its own filter chain, adding a new control means editing all four charts.

What we learned:
- A filter option such as "All" has to be handled in the logic, not added as data. The selection matched exactly the values in the column, so "All" had nothing to match.
- Coordinating views is mostly a design question about what each control should mean in each chart. Writing the table above before changing code would have saved us several rounds of trial and error.
- Fading and filtering carry different meanings. Fading keeps a comparison available, and filtering removes it. We chose between them for each chart based on the question it answers. 


### Shuroq's Individual Contributions
For Assignment-4, I primarily worked on the data preparation and the extra-credit K-Means portion on the final dashboard. My notable commits from the entire semester are listed in the table below:

| Assignment | Commit(s) | Date | What I did |
|---|---|---|---|
| Assignment 2 | `94b5f14`, `1debd73` | Oct 16 | Cleaned the weather and transport mode columns and added the derived variables used by the charts. |
| Assignment 2 | `65b1d46` | Oct 17 | Added to the Task 2 write-up on the data cleaning and the form revision. |
| Assignment 2 | `947d871`, `a77f0b8`, `f62a8f3` | Oct 20 to 22 | Drafted and refined the Task 6 write-up on moving from the Plotly chart to the linked Vega-Lite views. |
| Assignment 3 | `6728264`, `4d43318` | Nov 2 | Started the Task 2 evaluation design in the Assignment 3 write-up. |
| Assignment 3 | `cd0960b`, `c26b685` | Nov 3 | Added the figures for the static and interactive scatterplots. |
| Assignment 3 | `b9277d0` | Nov 9 | Added the Task 3 experiment files and results. My partners assisted me in this commit through google docs |
| Assignment 4 | `9db39cb`, `c9d63bc` | Nov 21 | Restructured the repository into assignment folders so the paths match across the write-ups. |
| Assignment 4 | `b7f91e1` | Nov 21 | Updated the final commute dataset for the Assignment 4 analysis. |
| Assignment 4 | `15a263e`, `1b6dc67` | Nov 25 and Dec 4 | Built the K-means extra credit: precomputed clusterings for k from 2 to 8, the cluster-colored trip map, the cluster summary, and the basemap highway lines. |
| Assignment 4 | `daf49dd`, `a5ff9b0`, `52c0fbc`, `4af5cc2` | Dec 5 and 6 | Added the Task 4 and extra credit headers, the Task 3 draft, the figure images, and the extra credit explanation. |

I also wrote technical challenge #1 above on precomputing K-means, and I made the layout and linking changes for the two-page interface.

### Sara's Individual Contributions
For Assignment-4, I primarily worked on the main commute-mode dashboard: the origin map, the shared weather and day filters, and the linked scatterplot, day bars, and mode summary. I also wrote the Task 1 section of this report. My notable commits from the entire semester are listed in the table below:

| Assignment | Commit(s) | Date | What I did |
|---|---|---|---|
| Assignment 1 | `82700d7`, `89b788d` | Oct 2 | Added the current dataset and the first Task 2 write-up in markdown format. |
| Assignment 1 | `3ab3d18`, `1397e89`, `dc292f4`| Oct 3 | Finalized the Task 2 and Task 6 write-ups and wrote my part of Task 5. |
| Assignment 2 | `946195c`, `cb4fd95` | Oct 16 | Created the Assignment 2 write-up and Task 1, and added the first code files. |
| Assignment 2 | `9a95abc`, `548badd`, `6382b6e` | Oct 19 | Wrote the code for my Task 4 visualizations, created their PNGs, and built the first Task 5 interaction. |
| Assignment 2 | `548badd`, `7f4bb7d` | Oct 19 | Updated the write-up with Task 4, fixed formatting, and completed Task 5. |
| Assignment 2 | `d7d021c`, `c4cbbf5`, `8f920b6`, `1b58840`, `b1cd072` | Oct 20 to 23 | Added the iteration image, README instructions, and the link to the write-up, and made final formatting updates. |
| Assignment 3 | `4268388`, `f414ee7`, `b4d6ac6` | Nov 1 | Created the Assignment 2 and 3 folders, moved earlier files into them, started the Task 1 scripts, and updated the README paths. |
| Assignment 3 | `871babd` | Nov 3 | Fixed the static scatterplots and reorganized the files. |
| Assignment 3 | `b84ddc8`, `8a161bb`, `8b706bc` | Nov 9 | Added the Task 3 experiment results CSV, removed a duplicate file, and fixed the experiment file. |
| Assignment 3 | `8b8d6fc` | Nov 13 | Fixed the static plot that rendered with empty panels and made small fixes to the Task 1 write-up. |
| Assignment 4 | `b6a28df` | Nov 25 | Built the analytics interface: `source-code/dashboard.py` with the origin map, scatterplot, day-of-week bars, and mode summary linked by shared weather, day, map, brush, and legend filters, plus the origin coordinate lookup `data/lookups/location_coords.csv`. |
| Assignment 4 | `0286f29` | Dec 5 | Wrote the Task 1 section of this README. |
| Assignment 4 | `5bb6f98` | Dec 5 | Added the before and after images for the evaluation-driven refinements. |

I also wrote technical challenge #2 above on coordinating one set of filters across four linked views.

### Masa's Individual Contributions

For Assignment 4, I primarily worked on the Task 2 findings, including the unresolved question, and part of Task 4. My notable commits from the entire semester are listed in the table below:

| Assignment   | Commit(s) | Date  | What I did     |
|--------------|-----------|------ |----------------|
| Assignment 1 | `5a60111` | Oct 3 | Added the Task 3 write-up on the dataset and domain questions. |
| Assignment 1 | `17d1aa6`, `27b4b68` | Oct 3 and 4 | Added my Task 5 sketches with their descriptions and finished the Task 5 section. |
| Assignment 1 | `e5862fa`, `ccf0cd1` | Oct 4 | Added refined sketches 3 and 4. |
| Assignment 1 | `b984396`, `a95daca`, `6fe5819` | Oct 4 | Updated the Assignment 1 write-up and README and made small fixes. |
| Assignment 2 | `e64f6e7`, `3bca419`, `cb51c08`, `433045b`, `87be8f5` | Oct 18 to 19 | Wrote the Task 3 data exploration for questions Q1 through Q5. |
| Assignment 2 | `a009fd3` | Oct 22 | Wrote the Task 7 current design section. |
| Assignment 3 | `e032666` | Nov 12 | Added the descriptive statistics for Task 4. |
| Assignment 3 | `7eef439`, `69b58ad` | Nov 12 and 13 | Added the Task 4 analysis notebook. |
| Assignment 3 | `76a9a88`, `54c72c7`, `d0db597` | Nov 13 | Added the Task 4 result visualizations, the comparison of performance between conditions, and the interpretation of the results. |
| Assignment 3 | `64b7ce2`, `5d1bb87` | Nov 13 | Wrote the Task 5 reflection and recommendations. |
| Assignment 3 | `a6d011e`, `3559283`, `7cfa01a` | Nov 13 | Made small fixes and updates to the Assignment 3 write-up. |
| Assignment 4 | `2c822a4`, `eed985c`, `002030b` | Dec 5, 9 and 11 | Wrote Findings 1, 2 and 3 for Task 2. |
| Assignment 4 | `815297e` | Dec 5 | Wrote the Task 2 section on the question the data could not resolve. |
| Assignment 4 | `afc32d7`, `34f5634` | Dec 5 and 11 | Updated the README and made small changes. |


### Overall Contributions
Not all of our work shows up in the commit history. Much of our planning, drafting, and feedback happened in Google Docs, including outlines, task breakdowns, draft write-ups, and comments on each other's sections. Many of the decisions in this report were made there, such as the change to our domain questions after the form revision, the rewording of the Assignment 3 Task 2 question after the pilot, and the choice to replace the weather dropdown with click-to-explore. Commits record which files changed, but not the discussion that led to those changes, so the contribution table above understates the time we spent shaping the design.

We met weekly as a group. In each meeting we reviewed the previous week's work, decided what to change, and assigned the next steps. We built on each other's work rather than working in isolation: one person's analysis often became the basis for another's visualization, and each visualization went through peer feedback before the next revision. That cycle of build, review, and revise is how the design moved through multiple iterations, from the sketches in Assignment 1 to the final two-page dashboard. We divided the work evenly across the assignments.

## Extra Credit: Interactive K-Means Clustering
As mentioned earlier, we extended the interface with an interactive k-means clustering layer on its own page, linked to the commute-mode dashboard by tabs. Trips are grouped on five standardized features: distance, commute duration, departure hour, and one-hot encoded weather, transport mode, and day of week. A slider sets the number of clusters (k) from 2 to 8, and the page updates in place. The trip map colors each dot by its cluster, the cluster summary shows each cluster's average and spread in commute time, and the heatmaps show what share of each cluster takes each mode and experiences each weather condition. Clicking a cluster in the legend highlights it across the trip map, scatterplot, day bars, and summary. Because the clusterings are precomputed for every value of k, changing the slider is immediate.

The feature serves our domain questions directly. For the first question, what indicates a longer commute, the clusters at k=4 averaged roughly 10, 16, 51, and 73 minutes, so the groups separate clearly by commute length. The longest-commute cluster consists of 99% train entries, and 40% cloudy, 31% Raining, and 28% sunny. Suggesting that train commutes are fairly consistent over weather, but longer commute times may mostly consist of train rides. For the second question, whether distance predicts mode, the mode-share heatmap shows whether the clusters separate by how far people travel. For the third, the weather heatmap shows whether any cluster depends on conditions. Moving the slider lets a viewer check whether a pattern holds at coarser or finer groupings, which is the analytical interaction the assignment asks for.

The method has several limitations. Choosing k is a judgment call, and the data does not pick a single correct value. K-means assumes roughly round clusters and treats every standardized feature as equally important, so the one-hot columns can push clusters toward categorical splits. Duration is one of the clustering inputs, so differences in commute time between clusters are partly built in and should not be read as an independent result. With 246 trips, small clusters may reflect a few people's habits. Results also depend on the feature set and the random seed. We fixed the seed (random_state=0) for reproducibility, but a different seed or feature set could produce different groups.
