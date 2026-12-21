# Standard benchmark

[Back to Sour Notes](../README.md)

How often does Standard identify a specific issue, and how often does it agree with the saved comparison label?

| Profile | App pair | Reviews | Coverage | Agreement | Same specific complaint |
|---|---|---:|---:|---:|---:|
| Quick commerce | Blinkit / Zepto | 2,000 | 70.5% | 59.5% | 898/1410 |
| Music streaming | Spotify / YouTube Music | 200 | 81.0% | 59.0% | 91/162 |
| Gaming | BGMI / Free Fire India | 200 | 44.5% | 75.0% | 49/89 |
| AI assistants | ChatGPT / Claude | 200 | 62.5% | 73.5% | 83/125 |
| Video streaming | Netflix / Prime Video | 200 | 75.5% | 59.5% | 89/151 |
| Food delivery | Swiggy / Zomato | 200 | 71.0% | 69.0% | 98/142 |
| Online shopping | Amazon / Flipkart | 200 | 58.0% | 69.5% | 77/116 |
| Ride booking | Uber / Ola | 200 | 64.0% | 53.0% | 76/128 |
| Payments & banking | Google Pay / PhonePe | 200 | 53.0% | 58.5% | 54/106 |
| Social media | Instagram / Snapchat | 200 | 52.5% | 60.0% | 74/105 |
| Travel | MakeMyTrip / Goibibo | 200 | 87.0% | 65.5% | 113/174 |
| Education | Duolingo / Physics Wallah | 200 | 58.5% | 59.5% | 74/117 |
| Fitness | Strava / MyFitnessPal | 200 | 72.5% | 66.0% | 103/145 |
| Dating | Tinder / Bumble | 200 | 76.0% | 60.0% | 103/152 |
| Productivity | Microsoft Word / Google Docs | 200 | 63.5% | 55.5% | 80/127 |
| All apps | AccuWeather / The Weather Channel | 200 | 75.0% | 66.0% | 112/150 |
| **Overall** | **32 apps** | **5,000** | **68.0%** | **61.8%** | **2,174/3,399** |

## Reading the numbers

- **Coverage** counts reviews assigned to one of seven specific complaint categories. The denominator includes every sampled review.
- **Agreement** counts identical category assignments across both methods, including cases where neither selected a specific issue. General feedback and Unclassified are combined for compatibility with older reports.
- **Same specific complaint** counts matches only among the reviews Standard assigned to a specific category. Across the benchmark, this was 64.0%.

Gaming shows why the distinction matters. Standard and the reference agreed on 150 of 200 reviews, but only 49 of those matches named a specific issue. The remaining 101 matches fell outside the seven complaint categories.

## Method and limits

The first five pairs use saved report labels, including local fallbacks where a model response failed validation. The other eleven use DeepSeek Flash labels generated with the same category names, without showing the model the Standard prediction. Earlier category names were mapped to their corresponding profile categories.

Samples come from low-rated Google Play reviews. Blinkit and Zepto contribute 40% of the reviews. Giving every profile equal weight yields 66.6% coverage and 63.1% agreement. Each profile was tested on only one pair.

These are development results. Some reviews informed the rules. In the later 2,200-review round, 881 reviews were reserved during tuning, keeping duplicate texts together within a pair. Exact nine-label agreement on that subset rose from 382 to 447 matches (43.4% to 50.7%). Results varied by industry. Ride booking lost two exact matches.

The small human-labelled check covered quick commerce only. Standard matched 35 of 50 original labels after merging the two residual groups. Model agreement cannot establish accuracy, severity quality or the usefulness of suggested experiments.

Only aggregate results are published. The source reviews, individual labels and API responses are excluded, so this repository cannot reproduce the historical run from scratch. New samples will differ.
