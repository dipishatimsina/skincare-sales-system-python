''' 
Function to parse a line of product data from the products.txt file.
Arguments:
  - line (str): The line containing product data to be parsed.
Returns:
  - A list of parts (strings) obtained by splitting the line based on commas.
'''
def parse_line(line):
    parts = []
    temp = ""
    for char in line:
        if char == ",":
            parts.append(temp.strip())
            temp = ""
        else:
            temp += char
    parts.append(temp.strip())
    return parts


''' 
Function to convert a string value to an integer.
Arguments:
  - value (str): The string representing a numeric value to be converted.
Returns:
  - The integer representation of the value, or 0 if conversion fails.
'''
def to_int(value):
    try:
        total = 0
        for char in value:
            if '0' <= char <= '9':
                total = total * 10 + (ord(char) - ord('0'))
            else:
                raise ValueError("Invalid digit")
        return total
    except:
        return 0


''' 
Function to read products from the "products.txt" file and parse them into a list of dictionaries.
Arguments:
  - None
Returns:
  - A list of dictionaries representing products, each containing name, brand, quantity, cost, country, and category.
'''
def read_products():
    products = []
    try:
        with open("products.txt", "r") as file:
            for line in file:
                if line.strip():
                    parts = parse_line(line)
                    if len(parts) == 6:
                        name = parts[0]
                        brand = parts[1]
                        qty = parts[2]
                        cost = parts[3]
                        country = parts[4]
                        category = parts[5]
                        product = {
                            "name": name,
                            "brand": brand,
                            "quantity": to_int(qty),
                            "cost": to_int(cost),
                            "country": country,
                            "category": category
                        }
                        products.append(product)
    except FileNotFoundError:
        print("products.txt file not found.")
    return products
