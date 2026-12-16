import openfoodfacts

from barcode import get_barcode

api = openfoodfacts.API(user_agent="CalTracker/1.0")
code = "3017620422003"

barcode = get_barcode()

result = api.product.get(barcode, fields=["code", "product_name"])
print(result)
