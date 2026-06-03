import os


for stock in ["CUPID", "ETERNAL"]:
    dy = "test_main_test"
    os.makedirs(dy, exist_ok=True)
    temp_parent = f"buy_sell_{stock}.txt"
    test_logic_name = f"{dy}/{temp_parent}"
    if temp_parent not in os.listdir(dy):
        with open(test_logic_name, "w") as ni:
            ni.write("buy")