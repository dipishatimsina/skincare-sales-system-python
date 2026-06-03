from datetime import datetime
from write import write_invoice, write_products

# Currency formatting (manual)
def format_currency(value):
    """
    Formats a numeric value as a currency string (Rs. <amount>).
    
    Arguments:
    value -- Numeric value to be formatted

    Returns:
    A string formatted as currency with 'Rs.' prefix and comma separators.
    """
    value = str(value)
    result = ''
    count = 0
    for i in range(len(value) - 1, -1, -1):
        result = value[i] + result
        count += 1
        if i != 0:
            if count == 3 or (count > 3 and (count - 3) % 2 == 0):
                result = ',' + result
    return "Rs. " + result

# Auto invoice filename
def get_next_invoice_filename(prefix="invoice"):
    """
    Generates the next available invoice filename based on a count stored in a text file.
    
    Arguments:
    prefix -- The prefix for the invoice filename (default: 'invoice')
    
    Returns:
    A string representing the filename for the next invoice.
    """
    try:
        with open("invoice_count.txt", "r") as f:
            count = int(f.read().strip())
    except:
        count = 0
    count += 1
    with open("invoice_count.txt", "w") as f:
        f.write(str(count))
    return f"{prefix}_{count}.txt"

def display_products(products):
    """
    Displays a list of products in a tabular format.
    
    Arguments:
    products -- A list of product dictionaries to be displayed
    
    Returns:
    None
    """
    if not products:
        print("No products to display.")
        return

    # Displaying the header with spacing
    print("\n{:<5} {:<20} {:<15} {:<10} {:<12} {:<15} {:<10}".format(
        "No.", "Product Name", "Brand", "Quantity", "Sell Price", "Country", "Category"))
    print("-" * 95)

    # Display the products
    for idx, p in enumerate(products, start=1):
        try:
            sell_price = p['cost'] * 2
            print("{:<5} {:<20} {:<15} {:<10} {:<12} {:<15} {:<10}".format(
                idx, p['name'], p['brand'], p['quantity'], sell_price, p['country'], p['category']))
        except KeyError as e:
            print(f"Error: Missing key {e} in product data")
            continue
    print("-" * 95)

def validate_customer_name(name):
    """
    Validates the customer name to ensure it only contains alphabetic characters and spaces.
    
    Arguments:
    name -- The customer name string to be validated
    
    Returns:
    True if the name is valid, False otherwise.
    """
    for char in name:
        if not (char.isalpha() or char == " "):
            return False
    return True

def validate_product_choice(choice, products):
    """
    Validates the product choice to ensure it's within the range of available products.
    
    Arguments:
    choice -- The selected product choice (index)
    products -- The list of available products
    
    Returns:
    True if the choice is valid, False otherwise.
    """
    return 0 <= choice < len(products)

def validate_quantity(quantity):
    """
    Validates if the quantity is a valid positive integer.
    
    Arguments:
    quantity -- The quantity string to be validated
    
    Returns:
    True if the quantity is a valid positive integer, False otherwise.
    """
    try:
        quantity = int(quantity)
        return quantity > 0
    except ValueError:
        return False
    

def sell_product(products):
    """
    Handles the process of selling a product, including displaying products, 
    validating input, calculating total cost, and generating an invoice.
    
    Arguments:
    products -- The list of products available for sale
    
    Returns:
    None
    """
    display_products(products)
    cart = []
    total_cost = 0
    VAT_RATE = 13  # as percentage

    customer = input("Enter customer name: ").strip()
    while not validate_customer_name(customer):
        print(" Invalid customer name. Only alphabetic characters are allowed.")
        customer = input("Enter customer name: ").strip()

    while True:
        try:
            choice = input("Select a product to buy (by number, 0 to finish): ").strip()
            choice = int(choice) - 1
            if choice == -1:
                break

            if not validate_product_choice(choice, products):
                print("Invalid product number. Please select a valid product from the list.")
                continue

            product = products[choice]
            quantity = input(f"How many {product['name']} would you like to buy? ").strip()

            if not validate_quantity(quantity):
                print("Quantity must be a valid number (no letters or symbols).")
                continue

            quantity = int(quantity)
            if quantity <= 0:
                print(" Quantity cannot be negative. Please enter a valid positive number.")
                continue

            free_items = quantity // 3
            if quantity + free_items > product['quantity']:
                print(f" You cannot purchase {quantity} {product['name']} because this will exceed the available stock after applying the free items promotion.")
                continue

            unit_price = product['cost'] * 2
            subtotal = quantity * unit_price
            total_cost += subtotal

            cart.append({
                "name": product['name'],
                "brand": product['brand'],
                "quantity": quantity,
                "free_items": free_items,
                "unit_price": unit_price,
                "subtotal": subtotal
            })

            product['quantity'] -= (quantity + free_items)

        except ValueError:
            print(" Invalid input. Please enter a valid number.")
            continue

    if len(cart) == 0:
        print(" No items purchased.")
        return

    # Prepare Invoice
    now = datetime.now()
    date = now.strftime("%Y-%m-%d %H:%M:%S")

    invoice = "Customer Invoice\n"
    invoice += "Name: " + customer + "\n"
    invoice += "Date: " + date + "\n\n"

    invoice += "{:<20} {:<5} {:<5} {:<12} {:<10}\n".format("Product", "Qty", "Free", "Unit Price", "Subtotal")
    invoice += "-" * 60 + "\n"

    for item in cart:
        invoice += "{:<20} {:<5} {:<5} {:<12} {:<10}\n".format(
            item['name'], item['quantity'], item['free_items'], item['unit_price'], item['subtotal'])

    invoice += "-" * 60 + "\n"

    # VAT calculation manually
    vat = (total_cost * VAT_RATE) // 100
    grand_total = total_cost + vat

    invoice += f"Subtotal: {total_cost}\n"
    invoice += f"VAT (13%): {vat}\n"
    invoice += f"Total: {grand_total}\n"
    write_invoice(invoice, "sale_invoice.txt")
    write_products(products)

    print("\nInvoice Generated and saved to sale_invoice.txt:\n")
    print(invoice)

def restock_product(products):
    """
    Handles the process of restocking multiple products, including updating their quantity and cost,
    generating a restock invoice, and saving the updated product list.
    
    Arguments:
    products -- The list of products available for restocking
    
    Returns:
    None
    """
    VAT_RATE = 13
    restock_cart = []
    display_products(products)

    vendor = input("Enter vendor name: ").strip()
    while not validate_customer_name(vendor):
        print("Invalid vendor name. Only alphabetic characters allowed.")
        vendor = input("Enter vendor name: ").strip()

    while True:
        try:
            choice = input("Enter the product number to restock (0 to finish): ").strip()
            if not (choice.isdigit() and int(choice) >= 0):
                print("Invalid input. Please enter a number.")
                continue

            choice = int(choice)
            if choice == 0:
                break


            if not validate_product_choice(choice, products):
                print("Invalid product number.")
                continue

            product = products[choice]

            quantity_input = input(f"How many {product['name']} to add? ").strip()
            if not validate_quantity(quantity_input):
                print("Invalid quantity. Enter a positive number.")
                continue

            quantity = int(quantity_input)

          
            cost_input = input(f"Enter new cost for {product['name']} (0 to keep existing): ").strip()
            if not (cost_input.isdigit() and int(cost_input) >= 0):
                print("Invalid cost input. Enter 0 or a positive number.")
                continue

            cost = int(cost_input)
            if cost == 0:
                cost = product['cost']

            product['quantity'] += quantity
            product['cost'] = cost

            subtotal = quantity * cost
            vat = subtotal * VAT_RATE // 100
            total = subtotal + vat

            restock_cart.append({
                "name": product['name'],
                "quantity": quantity,
                "unit_cost": cost,
                "subtotal": subtotal,
                "vat": vat,
                "total": total
            })

        except ValueError:
            print("Invalid input. Try again.")
            continue

    if not restock_cart:
        print("No products restocked.")
        return

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    invoice = "Vendor Restock Invoice\n"
    invoice += f"Vendor: {vendor}\nDate: {now}\n\n"
    invoice += "{:<20} {:<6} {:<12} {:<12} {:<10}\n".format(
        "Product", "Qty", "Unit Cost", "Subtotal", "VAT")
    invoice += "-" * 65 + "\n"

    subtotal_all = 0
    vat_all = 0

    for item in restock_cart:
        invoice += "{:<20} {:<6} {:<12} {:<12} {:<10}\n".format(
            item['name'],
            item['quantity'],
            format_currency(item['unit_cost']),
            format_currency(item['subtotal']),
            format_currency(item['vat'])
        )
        subtotal_all += item['subtotal']
        vat_all += item['vat']

    total_all = subtotal_all + vat_all

    invoice += "-" * 65 + "\n"
    invoice += f"Subtotal: {format_currency(subtotal_all)}\n"
    invoice += f"VAT (13%): {format_currency(vat_all)}\n"
    invoice += f"Total: {format_currency(total_all)}\n"

    filename = get_next_invoice_filename("restock_invoice")
    write_invoice(invoice, filename)
    write_products(products)

    print(f"\nInvoice saved to {filename}:\n")
    print(invoice)



# Add New Product function
def add_new_product(products):
    """
    Adds a new product to the inventory with details like name, brand, quantity, cost, and category.
    
    Arguments:
    products -- The list of products available for addition
    
    Returns:
    None
    """
    print("\n--- Add New Product ---")
    name = input("Enter product name: ").strip()
    brand = input("Enter product brand: ").strip()
    quantity = input("Enter product quantity: ").strip()
    cost = input("Enter product cost: ").strip()
    country = input("Enter product country: ").strip()
    
    # Validate input
    if not name or not brand or not quantity.isdigit() or not cost.isdigit() or not country:
        print("Invalid input. Please ensure all fields are filled correctly.")
        return
    
    # Convert quantity and cost to integer
    quantity = int(quantity)
    cost = int(cost)
    
    print("\nSelect product category:")
    print("1. Bodycare")
    print("2. Haircare")
    print("3. Facecare")
    print("4. Other")
    category_choice = input("Enter category number (1-4): ").strip()

    categories = ['Bodycare', 'Haircare', 'Facecare', 'Other']
    if category_choice not in ['1', '2', '3', '4']:
        print("Invalid choice. Please select a valid category.")
        return

    category = categories[int(category_choice) - 1]
    
    # Create the new product dictionary
    new_product = {
        "name": name,
        "brand": brand,
        "quantity": quantity,
        "cost": cost,
        "country": country,
        "category": category
    }

    # Add the new product to the products list
    products.append(new_product)
    
    # Save the updated product list
    write_products(products)

    print(f"\nNew product '{name}' added successfully!")

# Display Products by Category function
def display_products_by_category(products):
    """
    Displays products filtered by category.
    
    Arguments:
    products -- The list of products to be filtered
    
    Returns:
    None
    """
    categories = ["Bodycare", "Haircare", "Facecare", "Other"]
    
    print("\n--- Display Products by Category ---")
    print("Select category to view:")
    
    for i in range(len(categories)):
        print(f"{i + 1}. {categories[i]}")
    
    category_choice = input("Enter category number (1-4): ").strip()

    if category_choice not in ['1', '2', '3', '4']:
        print("Invalid input. Please enter a number between 1 and 4.")
        return
    
    selected_category = categories[int(category_choice) - 1]
    print(f"\n--- Products in '{selected_category}' Category ---")
    print("-" * 85)
    
    # Filter products by selected category
    filtered_products = [p for p in products if p['category'].strip().lower() == selected_category.lower()]
    
    if not filtered_products:
        print(f"No products available in the '{selected_category}' category.\n")
        return

    print("\n{:<5} {:<20} {:<9} {:<5} {:<7} {:<8} {:<27}".format(
        "No.", "Product Name", "Brand", "Quantity", "Sell Price", "Country", "Category"))
    print("-" * 85)
    
    # Display filtered products
    for idx, p in enumerate(filtered_products, start=1):
        sell_price = p['cost'] * 2
        print("{:<4} {:<20} {:<12} {:<8} {:<10} {:<12} {:<10}".format(
            idx, p['name'], p['brand'], p['quantity'], sell_price, p['country'], p['category']))

    print("-" * 85)
