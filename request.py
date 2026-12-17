import openfoodfacts

from barcode import normalise_barcode

api = openfoodfacts.API(user_agent="CalTracker/1.0")


def search_item(query):
    # basic search
    # will need to add filters.
    return api.product.text_search(query)


def get_item(code):
    print("Code:", code)
    code = normalise_barcode(code)
    print("Normalised:", code)
    return api.product.get(code, fields=["code", "product_name"])
