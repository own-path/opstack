# Ranking evidence and working hypotheses

Recheck official documentation and date/version before making time-sensitive platform claims. Different feeds, users and recommendation surfaces may use different models.

## Verified principles

- [X's published For You implementation](https://github.com/xai-org/x-algorithm) combines followed-account candidates and discovered candidates, then scores them from viewer-specific predictions, applies eligibility/filtering and ordering. [Weights in source](https://github.com/xai-org/x-algorithm/blob/main/home-mixer/params/param.rs) multiply predicted action probabilities or values, not observed raw counts. They are version-dependent and cannot establish a universal exchange rate between saves, replies, likes and reports. Network discovery means a small account can be shown to non-followers, not that all posts receive identical exposure.
- [YouTube Shorts discovery documentation](https://support.google.com/youtube/answer/11914225?co=YOUTUBE._YTVideoType%3Dshorts) describes viewer choice versus skipping, average duration and percentage watched, and satisfaction signals. It also notes competition, topic interest and seasonality. Do not generalize the Shorts model to every other platform.
- For other platforms, use current first-party documentation if available. Otherwise describe observations at the appropriate level of uncertainty.

## Turn useful hypotheses into editorial choices

| Hypothesis | Practical choice | Evidence to inspect |
| --- | --- | --- |
| Recency and initial response can influence distribution | Start with the strongest relevant claim or visual; choose posting times based on actual audience activity | Early vs later impressions measured consistently |
| Different actions convey different intent | Build material that readers can use and want to share | Saves, substantive replies, eligible shares, and goal conversions |
| Poor experience can reduce distribution | Align hook and payoff; no misleading rage bait | Hides, skip behavior, unsubscribes or negative feedback if available |
| Relevant audiences matter | Use a consistent topic lane and plain-language framing for neighboring audiences | Non-follower reach, audience fit and relevant new followers |
| Depth can earn time and return visits | Make each visual informative; use an appropriate length | Watch time, completion, saves, returning audience |
| Discussion and forwarding can extend discovery | Invite a real technical question, offer reusable evidence | Qualified replies, tracked referrals, shares; private forwarding is not fully observable |
| Novel creative structures may lose appeal over time | Vary presentation and test adaptations instead of cloning popular templates | Matched format performance by publication cohort |
| Smaller accounts can outperform larger ones on a given post | Compare distribution relative to account size and historical baseline; inspect counterexamples | Impressions per follower, qualified actions per impression, baseline spread |

The editorial inspiration is the field guide shared by [Kiriakos Petrakis](https://x.com/kiriakoscls4/status/2138013040142418259). Its specific early-hour gate, fixed engagement-weight hierarchy, bookmark-ratio cutoffs, impression bands, timing windows and format shelf lives are hypotheses, not verified platform constants. Never present those numbers as ground truth, a guarantee, or an instruction to manipulate the service.
