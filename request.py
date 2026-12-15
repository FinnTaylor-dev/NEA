import openfoodfacts

api = openfoodfacts.API(user_agent="CalTracker/1.0")
code = "3017620422003"
result = api.product.get(code, fields=["code", "product_name"])
print(result)
