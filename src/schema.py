from langchain_extraction import Schema, Field, ObjectArray

contract_schema = Schema(
    fields=[
        Field("Academy_Name", str),
        Field("DfE_Number", str),
        Field("MAT_Name", str),
        Field("Document_Type", str),
        Field("Access_Contact_Name", str),
        Field("Access_Contact_Email", str),
        Field("Customer_Contact_Name", str),
        Field("Customer_Contact_Email", str),
        Field("Start_Date", str),
        Field("Permitted_Users", str),
        Field("Implementation", list),
        ObjectArray("Products", {
            "Product_Name": str,
            "Price_Per_Unit": str,
            "No_of_Units": str,
            "Annual_SaaS_Fee": str
        }),
        Field("Annual_SaaS_Fee_Total", str),
        Field("Customer_Success_Plan_Level", str),
        Field("Customer_Success_Plan_Fees", str),
        Field("Total_Annual_Fee", str),
        Field("Has_Product", bool),
    ]
)
