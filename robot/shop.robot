*** Settings ***
Documentation     Business-readable checks of the shop's most important flows.
Library           ShopLibrary.py
Test Setup        Open Shop
Test Teardown     Close Shop And Keep Evidence


*** Test Cases ***
Customer Can Buy The Cheapest Product
    Log In    standard_user    secret_sauce
    Products Should Be Visible
    ${product}=    Add Cheapest Product To Cart
    Open Cart
    Cart Should Contain Only    ${product}
    Check Out As    Aino    Virtanen    00100
    Order Should Be Confirmed

Locked Out Customer Is Refused
    Log In    locked_out_user    secret_sauce
    Login Error Should Contain    Sorry, this user has been locked out.

Wrong Password Is Refused
    Log In    standard_user    wrong_password
    Login Error Should Contain    Username and password do not match any user


*** Keywords ***
Close Shop And Keep Evidence
    Run Keyword If Test Failed    Save Screenshot    ${TEST NAME}
    Close Shop
