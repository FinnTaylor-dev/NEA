def normalise_barcode(barcode: str) -> str:
    barcode = barcode.lstrip("0")
    if len(barcode) == 7:
        barcode = barcode.zfill(8)
    elif 8 <= len(barcode):
        barcode = barcode.zfill(13)

    return barcode


def calculate_check_digit(gtin: str) -> str:
    # calculates the check digit from the GTIN(Global Trade Item Number).
    gtin = gtin[:-1]  # remove the last digit (the check digit)
    digits = tuple(d for d in reversed(gtin))

    checkcode = (
        10
        - ((sum(int(d) for d in digits[::2]) * 3) + (sum(int(d) for d in digits[1::2])))
        % 10
    )
    return str(checkcode) if 0 < checkcode <= 9 else [-1]


def validate_barcode(gtin: str) -> bool:
    if len(gtin) < 2:
        raise ValueError(f"invlaid barcode:{gtin}")
    return calculate_check_digit(gtin) == gtin[-1]


def get_barcode() -> str:
    barcode = input("Enter barcode:")
    code = normalise_barcode(barcode)
    if validate_barcode(code) == 1:
        return code
    else:
        raise ValueError(f"invalid barcode:{barcode}")
