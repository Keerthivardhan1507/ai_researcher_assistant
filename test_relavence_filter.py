from src.tools.relevance_filter import filter_relevant_results

research_task = "Challenges in solar panel efficiency and energy storage"

search_results = [
    {
        "title": "Solar Panel Efficiency Improvements",
        "url": "https://example.com/solar-efficiency",
        "content": "Advanced photovoltaic materials and improved cell designs can increase solar panel conversion efficiency."
    },
    {
        "title": "Battery Storage Challenges",
        "url": "https://example.com/battery-storage",
        "content": "Energy storage systems face challenges related to battery degradation, installation costs and limited storage capacity."
    },
    {
        "title": "Cricket History",
        "url": "https://example.com/cricket",
        "content": "Cricket is a popular sport played internationally. It has a long history and many famous players."
    }
]

relavent_results = filter_relevant_results(research_task,search_results)


print("\nTotal Results:",len(search_results))
print("\nRelavent Results:",len(relavent_results))

for item in relavent_results:
    print("\nTitle:",item["title"])
    print("\nsimilarityscore:",round(item["similarity_score"],4))

