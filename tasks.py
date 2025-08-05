from robocorp.tasks import task
from robocorp import browser
from RPA.HTTP import HTTP
from RPA.Tables import Tables
from RPA.PDF import PDF
import os
from RPA.Archive import Archive



@task
def order_robots_from_RobotSpareBin():
    """
    Orders robots from RobotSpareBin Industries Inc.
    Saves the order HTML receipt as a PDF file.
    Saves the screenshot of the ordered robot.
    Embeds the screenshot of the robot to the PDF receipt.
    Creates ZIP archive of the receipts and the images.
    """
    browser.configure(
        slowmo=100,
    )
    open_website()
    orders = get_orders()
    for order in orders:
        order_number = order["Order number"]
        print(order)
        close_annoying_modal()
        fill_the_form(order)
        store_receipt_as_pdf(order_number)
        screenshot_robot(order_number)
        screenshot = f"output/screenshots/screenshot_{order_number}.png"
        pdf_file = f"output/receipts/order_{order_number}.pdf"
        embed_screenshot_to_receipt(screenshot, pdf_file, order_number)
        order_another_robot()
    archive_receipts()
    

def open_website():
    """Navigates to the given URL"""  
    browser.goto("https://robotsparebinindustries.com/#/robot-order")

def get_orders():
    """Downloads the orders and reads it into a table"""
    http = HTTP()
    tables = Tables()

    url = "https://robotsparebinindustries.com/orders.csv"
    path = "orders.csv"
    http.download(url, target_file=path, overwrite=True)

    return tables.read_table_from_csv(path=path, header=True)

def close_annoying_modal():
    """Closes pop up"""
    page = browser.page()
    page.click("button:text('Yep')")

def fill_the_form(order):
    """Fills the form for all orders"""
    page = browser.page()
    page.select_option("#head", order["Head"])
    page.click(f'input[name="body"][value="{order["Body"]}"]')
    page.fill('input[placeholder^="Enter the part"]', order["Legs"])
    page.fill("#address", order["Address"])
    
    """Preview the order"""
    page.click("button:text('preview')")

    """Submit the order"""
    submit_order_with_retry()

def submit_order_with_retry():
    """Submit order with retries"""
    page = browser.page()

    while True:
        page.click("button:text('order')")
        page.wait_for_timeout(1000) 

        if page.query_selector("div.alert-danger"):
            print("Order failed. Retrying...")
        else:
            print("Order succeeded!")
            break
    
    

def store_receipt_as_pdf(order_number):
    """store the receipt as pdf"""
    page = browser.page()
    pdf = PDF()

    # Get the HTML of the receipt element
    receipt_html = page.locator("#receipt").inner_html()

    # Create the output folder
    output_dir = os.path.join("output", "receipts")
    os.makedirs(output_dir, exist_ok=True)

    # Define the PDF file path
    pdf_path = os.path.join(output_dir, f"order_{order_number}.pdf")

    # Create PDF from HTML
    pdf.html_to_pdf(receipt_html, pdf_path)

    print(f"Saved PDF for order {order_number} at {pdf_path}")
    return pdf_path

def screenshot_robot(order_number):
    """Create screenshot of preview robot and save"""
    page = browser.page()
    output_robot = os.path.join("output", "screenshots")
    os.makedirs(output_robot, exist_ok=True)

    screenshot_path = os.path.join(output_robot, f"screenshot_{order_number}.png")
    robot_ss = page.locator("#robot-preview-image") 
    robot_ss.screenshot(path=screenshot_path)

    print(f"Saved Screenshot for order {order_number} at {screenshot_path}")
    return screenshot_path
    
def embed_screenshot_to_receipt(screenshot, pdf_file, order_number):
    pdf = PDF()

    invoices_dir = os.path.join("output", "invoices")
    os.makedirs(invoices_dir, exist_ok=True)
    invoice_path = os.path.join(invoices_dir, f"invoice_{order_number}.pdf")

    list_of_files = [
        pdf_file,
        screenshot,]
    
    pdf.add_files_to_pdf(files=list_of_files,
                         target_document = invoice_path)
    
    print(f"Embedded screenshot into PDF: {invoice_path}")
    return invoice_path

def order_another_robot():
    """Click order another robot"""
    page = browser.page()
    page.click("button:text('ORDER ANOTHER ROBOT')")


def archive_receipts():
    """Archive invoices into zipfile"""
    lib = Archive()

    files_to_zip = "output/invoices"
    zip_name = "invoices_zip.zip"
    lib.archive_folder_with_zip(files_to_zip, zip_name)





    
    








    
   
   
