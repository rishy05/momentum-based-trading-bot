import os 
import json
dir_name = "analysis_images"

needed_companies = []

for i in os.listdir(dir_name):
    ii = i.split("_")[-1]

    needed_nn = ii[:-4]

    needed_companies.append(needed_nn)


print(needed_companies)

with open("all_stocks.json", "w") as ww:
    json.dump(needed_companies, ww)