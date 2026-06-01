''' 
Function to write the list of products to the "products.txt" file.
Arguments:
  - products (list of dicts): The list of product dictionaries to be written to the file.
Returns:
  - None (writes directly to the file).
'''
def write_products(products):
    with open("products.txt", "w") as file:
        for p in products:
            line = f"{p['name']}, {p['brand']}, {p['quantity']}, {p['cost']}, {p['country']}, {p['category']}\n"
            file.write(line)


''' 
Function to write the invoice details to a specified file.
Arguments:
  - text (str): The invoice details to be written.
  - filename (str): The name of the file where the invoice should be saved.
Returns:
  - None (writes directly to the file).
'''
def write_invoice(text, filename):
    with open(filename, "w") as file:
        file.write(text)



