import os
import uuid
from datetime import date, timedelta

import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


BASE_URL = os.getenv("BASE_URL", "http://localhost:8084")


@pytest.fixture
def driver():
    options = webdriver.ChromeOptions()
    options.binary_location = "/usr/bin/chromium"

    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1365,900")

    service = Service("/usr/bin/chromedriver")
    browser = webdriver.Chrome(service=service, options=options)

    yield browser

    browser.quit()


def unique_value():
    return uuid.uuid4().hex[:8]

def create_student(driver):
    suffix = unique_value()

    name = f"Test Student {suffix}"
    email = f"student_{suffix}@example.com"
    department = "Computer Science"

    driver.get(f"{BASE_URL}/students.php")

    driver.find_element(By.NAME, "name").send_keys(name)
    driver.find_element(By.NAME, "email").send_keys(email)
    driver.find_element(By.NAME, "department").send_keys(department)

    driver.find_element(By.CSS_SELECTOR, "form button.btn").click()

    WebDriverWait(driver, 10).until(
        EC.text_to_be_present_in_element(
            (By.CLASS_NAME, "alert"), "Student added successfully."
        )
    )

    return name, email

def create_event(driver):
    suffix = unique_value()

    title = f"Test Event {suffix}"
    event_date = (date.today() + timedelta(days=30)).isoformat()

    driver.get(f"{BASE_URL}/events.php")

    driver.find_element(By.NAME, "title").send_keys(title)

    driver.find_element(By.NAME, "description").send_keys(
        "Automated Selenium testing event"
    )

    # Set date using JavaScript to avoid Chromium date-format issues
    date_field = driver.find_element(By.NAME, "event_date")

    driver.execute_script("""
        arguments[0].value = arguments[1];
        arguments[0].dispatchEvent(new Event('input', {bubbles: true}));
        arguments[0].dispatchEvent(new Event('change', {bubbles: true}));
    """, date_field, event_date)

    driver.find_element(By.NAME, "venue").send_keys("Testing Lab")

    capacity = driver.find_element(By.NAME, "capacity")
    capacity.clear()
    capacity.send_keys("50")

    driver.find_element(By.CSS_SELECTOR, "form button.btn").click()

    WebDriverWait(driver, 10).until(
        EC.text_to_be_present_in_element(
            (By.CLASS_NAME, "alert"), "Event added successfully."
        )
    )

    return title



def register_student(driver, student_name, event_title):
    driver.get(f"{BASE_URL}/registrations.php")

    student_select = driver.find_element(By.NAME, "student_id")
    event_select = driver.find_element(By.NAME, "event_id")

    student_select.find_element(
        By.XPATH, f".//option[normalize-space()='{student_name}']"
    ).click()

    event_select.find_element(
        By.XPATH, f".//option[contains(normalize-space(), '{event_title}')]"
    ).click()

    driver.find_element(By.CSS_SELECTOR, "form button.btn").click()


# TEST 01: Dashboard opens successfully
def test_dashboard_opens(driver):
    driver.get(BASE_URL)

    assert driver.find_element(By.TAG_NAME, "body").is_displayed()


# TEST 02: Dashboard displays the correct heading
def test_dashboard_heading(driver):
    driver.get(BASE_URL)

    heading = driver.find_element(By.TAG_NAME, "h1")

    assert heading.text == "Campus Event Management System"


# TEST 03: Dashboard displays three statistics
def test_dashboard_statistics(driver):
    driver.get(BASE_URL)

    statistics = driver.find_elements(By.CSS_SELECTOR, ".card .stat")

    assert len(statistics) == 3


# TEST 04: Navigation links are available
def test_navigation_links(driver):
    driver.get(BASE_URL)

    expected_links = [
        "Dashboard",
        "Events",
        "Students",
        "Registrations"
    ]

    actual_links = [
        link.text
        for link in driver.find_elements(By.CSS_SELECTOR, ".links a")
    ]

    for link in expected_links:
        assert link in actual_links


# TEST 05: Students page opens
def test_students_page_opens(driver):
    driver.get(f"{BASE_URL}/students.php")

    assert driver.find_element(By.TAG_NAME, "h1").text == "Students"


# TEST 06: Student form contains all required fields
def test_student_form_fields(driver):
    driver.get(f"{BASE_URL}/students.php")

    assert driver.find_element(By.NAME, "name")
    assert driver.find_element(By.NAME, "email")
    assert driver.find_element(By.NAME, "department")


# TEST 07: Student form fields are required
def test_student_required_fields(driver):
    driver.get(f"{BASE_URL}/students.php")

    for field in ["name", "email", "department"]:
        element = driver.find_element(By.NAME, field)
        assert element.get_attribute("required") is not None


# TEST 08: Add a new student
def test_add_student(driver):
    name, email = create_student(driver)

    assert "Student added successfully." in driver.find_element(
        By.CLASS_NAME, "alert"
    ).text


# TEST 09: Verify the newly added student
def test_verify_student(driver):
    name, email = create_student(driver)

    page = driver.find_element(By.TAG_NAME, "body").text

    assert name in page
    assert email in page


# TEST 10: Delete a student
def test_delete_student(driver):
    name, email = create_student(driver)

    row = driver.find_element(
        By.XPATH, f"//tr[td[contains(normalize-space(), '{email}')]]"
    )

    driver.execute_script(
        "arguments[0].scrollIntoView({block: 'center'});", row
    )

    driver.execute_script(
        "window.confirm = function() { return true; };"
    )

    row.find_element(By.CSS_SELECTOR, "button.danger").click()

    WebDriverWait(driver, 10).until(
        EC.text_to_be_present_in_element(
            (By.CLASS_NAME, "alert"), "Student deleted."
        )
    )

    assert email not in driver.find_element(By.TAG_NAME, "body").text


# TEST 11: Events page opens
def test_events_page_opens(driver):
    driver.get(f"{BASE_URL}/events.php")

    assert driver.find_element(By.TAG_NAME, "h1").text == "Events"


# TEST 12: Event form contains all required fields
def test_event_form_fields(driver):
    driver.get(f"{BASE_URL}/events.php")

    fields = [
        "title",
        "description",
        "event_date",
        "venue",
        "capacity"
    ]

    for field in fields:
        assert driver.find_element(By.NAME, field)


# TEST 13: Add a new event
def test_add_event(driver):
    title = create_event(driver)

    assert "Event added successfully." in driver.find_element(
        By.CLASS_NAME, "alert"
    ).text


# TEST 14: Verify the newly added event
def test_verify_event(driver):
    title = create_event(driver)

    assert title in driver.find_element(By.TAG_NAME, "body").text


# TEST 15: Registrations page opens
def test_registrations_page_opens(driver):
    driver.get(f"{BASE_URL}/registrations.php")

    assert driver.find_element(By.TAG_NAME, "h1").text == "Registrations"


# TEST 16: Registration dropdowns contain available records
def test_registration_dropdowns(driver):
    driver.get(f"{BASE_URL}/registrations.php")

    students = driver.find_element(
        By.NAME, "student_id"
    ).find_elements(By.TAG_NAME, "option")

    events = driver.find_element(
        By.NAME, "event_id"
    ).find_elements(By.TAG_NAME, "option")

    assert len(students) > 1
    assert len(events) > 1


# TEST 17: Register a student for an event
def test_register_student(driver):
    student_name, email = create_student(driver)
    event_title = create_event(driver)

    register_student(driver, student_name, event_title)

    WebDriverWait(driver, 10).until(
        EC.text_to_be_present_in_element(
            (By.CLASS_NAME, "alert"), "Registration successful."
        )
    )

    assert student_name in driver.find_element(
        By.TAG_NAME, "body"
    ).text


# TEST 18: Reject duplicate registration
def test_duplicate_registration(driver):
    student_name, email = create_student(driver)
    event_title = create_event(driver)

    # First registration should succeed
    register_student(driver, student_name, event_title)

    WebDriverWait(driver, 10).until(
        EC.text_to_be_present_in_element(
            (By.CLASS_NAME, "alert"), "Registration successful."
        )
    )

    # Attempt the same registration again
    register_student(driver, student_name, event_title)

    # MySQL unique constraint should reject the duplicate
    WebDriverWait(driver, 10).until(
        EC.text_to_be_present_in_element(
            (By.TAG_NAME, "body"), "Duplicate entry"
        )
    )

    page_text = driver.find_element(By.TAG_NAME, "body").text

    assert "Duplicate entry" in page_text
    assert "Registration successful." not in page_text

# EXTRA TEST: Cancel a registration
def test_cancel_registration(driver):
    student_name, email = create_student(driver)
    event_title = create_event(driver)

    register_student(driver, student_name, event_title)

    WebDriverWait(driver, 10).until(
        EC.text_to_be_present_in_element(
            (By.CLASS_NAME, "alert"), "Registration successful."
        )
    )

    row = driver.find_element(
        By.XPATH,
        f"//tr[td[contains(normalize-space(), '{student_name}')] "
        f"and td[contains(normalize-space(), '{event_title}')]]"
    )

    row.find_element(By.CSS_SELECTOR, "button.danger").click()

    WebDriverWait(driver, 10).until(
        EC.text_to_be_present_in_element(
            (By.CLASS_NAME, "alert"), "Registration cancelled."
        )
    )

    remaining_rows = driver.find_elements(
        By.XPATH,
        f"//tr[td[contains(normalize-space(), '{student_name}')] "
        f"and td[contains(normalize-space(), '{event_title}')]]"
    )

    assert len(remaining_rows) == 0
